"""Deterministic, educational primitives for variant-evidence auditing.

This module intentionally does not implement a clinical ACMG/AMP classifier. It
normalizes declared records, applies a small visible educational rule table,
and preserves conflicts and missing context for human review.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


VALID_STRENGTHS = {
    "STAND_ALONE",
    "VERY_STRONG",
    "STRONG",
    "MODERATE",
    "SUPPORTING",
    "NOT_APPLICABLE",
}
VALID_DIRECTIONS = {
    "SUPPORTS_PATHOGENIC",
    "SUPPORTS_BENIGN",
    "CONFLICTING",
    "UNSPECIFIED",
}

# Educational weights only. They are not ACMG/AMP or ClinGen clinical rules.
EDUCATIONAL_RULES: dict[tuple[str, str], int] = {
    ("PVS1", "VERY_STRONG"): 8,
    ("PVS1", "STRONG"): 4,
    ("PS", "STRONG"): 4,
    ("PS", "MODERATE"): 2,
    ("PM", "MODERATE"): 2,
    ("PM", "SUPPORTING"): 1,
    ("PP", "SUPPORTING"): 1,
    ("BA1", "STAND_ALONE"): -8,
    ("BS", "STRONG"): -4,
    ("BS", "MODERATE"): -2,
    ("BP", "SUPPORTING"): -1,
}


@dataclass(frozen=True)
class EvidenceRecord:
    variant_id: str
    chromosome: str
    position: int
    reference: str
    alternate: str
    assembly: str
    gene: str
    transcript: str
    condition: str
    evidence_code: str
    strength: str
    direction: str
    classification_context: str
    source_database: str
    source_record: str
    submitter: str
    review_status: str
    assertion_criteria: str
    evidence_date: str
    rationale: str
    license: str
    fixture_status: str


@dataclass(frozen=True)
class EvidenceScore:
    variant_id: str
    total_score: int
    positive_rows: int
    negative_rows: int
    unresolved_rows: int
    educational_category: str
    status: str
    note: str


def normalize_allele(value: str) -> str:
    value = value.strip().upper()
    if not value or any(char not in "ACGTN-" for char in value):
        raise ValueError(f"invalid educational allele: {value!r}")
    return value


def normalize_record(record: EvidenceRecord) -> EvidenceRecord:
    """Normalize presentation while retaining assembly and source context."""
    chromosome = record.chromosome.strip().removeprefix("chr") or record.chromosome.strip()
    if record.position <= 0:
        raise ValueError(f"position must be positive: {record.position}")
    return EvidenceRecord(
        variant_id=record.variant_id.strip(),
        chromosome=chromosome,
        position=record.position,
        reference=normalize_allele(record.reference),
        alternate=normalize_allele(record.alternate),
        assembly=record.assembly.strip(),
        gene=record.gene.strip(),
        transcript=record.transcript.strip(),
        condition=record.condition.strip(),
        evidence_code=record.evidence_code.strip().upper(),
        strength=record.strength.strip().upper(),
        direction=record.direction.strip().upper(),
        classification_context=record.classification_context.strip(),
        source_database=record.source_database.strip(),
        source_record=record.source_record.strip(),
        submitter=record.submitter.strip(),
        review_status=record.review_status.strip(),
        assertion_criteria=record.assertion_criteria.strip(),
        evidence_date=record.evidence_date.strip(),
        rationale=record.rationale.strip(),
        license=record.license.strip(),
        fixture_status=record.fixture_status.strip().upper(),
    )


def rule_prefix(code: str) -> str:
    if code.startswith("PVS1"):
        return "PVS1"
    if code.startswith("PS"):
        return "PS"
    if code.startswith("PM"):
        return "PM"
    if code.startswith("PP"):
        return "PP"
    if code.startswith("BA1"):
        return "BA1"
    if code.startswith("BS"):
        return "BS"
    if code.startswith("BP"):
        return "BP"
    return code


def educational_weight(record: EvidenceRecord) -> int | None:
    if record.direction in {"CONFLICTING", "UNSPECIFIED"}:
        return None
    base = EDUCATIONAL_RULES.get((rule_prefix(record.evidence_code), record.strength))
    if base is None:
        return None
    if record.direction == "SUPPORTS_PATHOGENIC" and base > 0:
        return base
    if record.direction == "SUPPORTS_BENIGN" and base < 0:
        return base
    return None


def score_records(records: Iterable[EvidenceRecord]) -> EvidenceScore:
    normalized = [normalize_record(record) for record in records]
    if not normalized:
        return EvidenceScore("UNKNOWN", 0, 0, 0, 0, "NO_EVIDENCE", "REAL_CONTEXT_INCOMPLETE", "no evidence rows were supplied")
    variant_id = normalized[0].variant_id
    total = 0
    positive = negative = unresolved = 0
    for record in normalized:
        weight = educational_weight(record)
        if weight is None:
            unresolved += 1
        elif weight > 0:
            positive += 1
            total += weight
        else:
            negative += 1
            total += weight
    if total >= 8:
        category = "EDUCATIONAL_PATHOGENICITY_SUPPORT"
    elif total <= -8:
        category = "EDUCATIONAL_BENIGN_SUPPORT"
    else:
        category = "EDUCATIONAL_INDETERMINATE"
    status = "EDUCATIONAL_SUMMARY_ONLY"
    note = "point audit is educational and not a clinical classification"
    return EvidenceScore(variant_id, total, positive, negative, unresolved, category, status, note)


def detect_conflicts(records: Iterable[EvidenceRecord]) -> list[dict[str, str]]:
    normalized = [normalize_record(record) for record in records]
    conflicts: list[dict[str, str]] = []
    by_variant: dict[str, list[EvidenceRecord]] = {}
    for record in normalized:
        by_variant.setdefault(record.variant_id, []).append(record)
    for variant_id, group in by_variant.items():
        directions = {record.direction for record in group if record.direction in {"SUPPORTS_PATHOGENIC", "SUPPORTS_BENIGN"}}
        classifications = {record.classification_context for record in group if record.classification_context and record.classification_context not in {"NOT_PROVIDED", "NONE"}}
        review_statuses = {record.review_status for record in group}
        if len(directions) > 1:
            conflicts.append({"variant_id": variant_id, "category": "evidence_direction", "severity": "HIGH", "state": "CONFLICTING", "detail": "records contain both pathogenic-supporting and benign-supporting directions"})
        if len(classifications) > 1:
            conflicts.append({"variant_id": variant_id, "category": "classification", "severity": "HIGH", "state": "CONFLICTING", "detail": "declared classification contexts disagree: " + "; ".join(sorted(classifications))})
        if any(status in {"no assertion criteria provided", "NO_ASSERTION_CRITERIA"} for status in review_statuses):
            conflicts.append({"variant_id": variant_id, "category": "review", "severity": "MEDIUM", "state": "CONTEXT_INCOMPLETE", "detail": "at least one record lacks assertion criteria or review support"})
        context_fields = ("assembly", "condition")
        for field in context_fields:
            if any(not getattr(record, field) for record in group):
                conflicts.append({"variant_id": variant_id, "category": field, "severity": "HIGH", "state": "CONTEXT_INCOMPLETE", "detail": f"at least one evidence row lacks {field}"})
    return conflicts

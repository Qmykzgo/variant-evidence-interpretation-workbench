"""TSV I/O for variant-evidence records."""

from __future__ import annotations

import csv
from pathlib import Path

from .core import EvidenceRecord

EVIDENCE_FIELDS = [
    "variant_id", "chromosome", "position", "reference", "alternate", "assembly",
    "gene", "transcript", "condition", "evidence_code", "strength", "direction",
    "classification_context", "source_database", "source_record", "submitter",
    "review_status", "assertion_criteria", "evidence_date", "rationale", "license",
    "fixture_status",
]


def read_records(path: Path) -> list[EvidenceRecord]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = set(EVIDENCE_FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"evidence table missing columns: {', '.join(sorted(missing))}")
        records: list[EvidenceRecord] = []
        for line_no, row in enumerate(reader, start=2):
            try:
                records.append(EvidenceRecord(
                    variant_id=row["variant_id"], chromosome=row["chromosome"], position=int(row["position"]),
                    reference=row["reference"], alternate=row["alternate"], assembly=row["assembly"],
                    gene=row["gene"], transcript=row["transcript"], condition=row["condition"],
                    evidence_code=row["evidence_code"], strength=row["strength"], direction=row["direction"],
                    classification_context=row["classification_context"], source_database=row["source_database"],
                    source_record=row["source_record"], submitter=row["submitter"], review_status=row["review_status"],
                    assertion_criteria=row["assertion_criteria"], evidence_date=row["evidence_date"],
                    rationale=row["rationale"], license=row["license"], fixture_status=row["fixture_status"],
                ))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {line_no}: invalid evidence row: {exc}") from exc
        return records


def write_records(path: Path, records: list[EvidenceRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=EVIDENCE_FIELDS, delimiter="\t")
        writer.writeheader()
        for record in records:
            writer.writerow({field: getattr(record, field) for field in EVIDENCE_FIELDS})

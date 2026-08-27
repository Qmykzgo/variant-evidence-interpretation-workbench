#!/usr/bin/env python3
"""Validate evidence records without network access or clinical inference."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evidence.core import VALID_DIRECTIONS, VALID_STRENGTHS
from evidence.io import EVIDENCE_FIELDS

VALID_FIXTURES = {"REAL", "REAL_UNREVIEWED", "EDUCATIONAL_FIXTURE", "STUB"}
VALID_CONTEXTS = {"GERMLINE_MENDELIAN", "SOMATIC_CLINICAL_IMPACT", "SOMATIC_ONCOGENICITY", "EDUCATIONAL_CONTEXT", "NOT_PROVIDED"}


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = set(EVIDENCE_FIELDS) - set(reader.fieldnames or [])
        errors.extend(f"missing required column: {field}" for field in sorted(missing))
        if errors:
            return errors
        rows = list(reader)
    if not rows:
        return ["evidence table must contain at least one row"]
    for line_no, row in enumerate(rows, start=2):
        for field in EVIDENCE_FIELDS:
            if not row.get(field, "").strip():
                errors.append(f"line {line_no}: {field} is empty")
        try:
            position = int(row["position"])
            if position <= 0:
                errors.append(f"line {line_no}: position must be positive")
        except ValueError:
            errors.append(f"line {line_no}: position must be an integer")
        if row["strength"] not in VALID_STRENGTHS:
            errors.append(f"line {line_no}: unsupported strength {row['strength']}")
        if row["direction"] not in VALID_DIRECTIONS:
            errors.append(f"line {line_no}: unsupported direction {row['direction']}")
        if row["classification_context"] not in VALID_CONTEXTS:
            errors.append(f"line {line_no}: unsupported classification context {row['classification_context']}")
        if row["fixture_status"] not in VALID_FIXTURES:
            errors.append(f"line {line_no}: fixture_status must be one of {sorted(VALID_FIXTURES)}")
        if row["fixture_status"] in {"EDUCATIONAL_FIXTURE", "STUB"} and not row["variant_id"].startswith("EDUCATIONAL_"):
            errors.append(f"line {line_no}: educational rows must use an explicitly synthetic variant_id")
        if row["fixture_status"] == "REAL" and row["source_database"] == "EDUCATIONAL_FIXTURE":
            errors.append(f"line {line_no}: REAL row cannot use educational source database")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_evidence.py EVIDENCE.tsv", file=sys.stderr)
        return 2
    errors = validate(Path(sys.argv[1]))
    if errors:
        print("EVIDENCE_INVALID")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("EVIDENCE_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Run an educational variant-evidence audit from a TSV ledger."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

if __package__ in {None, ""}:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evidence.core import detect_conflicts, normalize_record, score_records
from evidence.io import read_records


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--conflicts", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--mode", default="EDUCATIONAL_FIXTURE")
    args = parser.parse_args()

    records = [normalize_record(record) for record in read_records(args.evidence)]
    summary = score_records(records)
    conflicts = detect_conflicts(records)
    write_tsv(args.summary, ["variant_id", "total_score", "positive_rows", "negative_rows", "unresolved_rows", "educational_category", "status", "note"], [{
        "variant_id": summary.variant_id,
        "total_score": str(summary.total_score),
        "positive_rows": str(summary.positive_rows),
        "negative_rows": str(summary.negative_rows),
        "unresolved_rows": str(summary.unresolved_rows),
        "educational_category": summary.educational_category,
        "status": summary.status,
        "note": summary.note,
    }])
    write_tsv(args.conflicts, ["variant_id", "category", "severity", "state", "detail"], conflicts)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("w", encoding="utf-8") as handle:
        handle.write("# Variant evidence interpretation audit\n\n")
        handle.write(f"**Run mode:** `{args.mode}`  \n**Status:** `EDUCATIONAL_SUMMARY_ONLY`\n\n")
        handle.write("> This report is an educational evidence-ledger audit, not a clinical classification, diagnosis, treatment recommendation, or laboratory report. It does not replace expert review.\n\n")
        handle.write("## Summary\n\n")
        handle.write(f"The ledger contains **{len(records)}** evidence rows for `{summary.variant_id}`. The visible point total is **{summary.total_score}**, with {summary.positive_rows} positive-direction rows, {summary.negative_rows} negative-direction rows, and {summary.unresolved_rows} unresolved rows.\n\n")
        handle.write(f"Educational category: `{summary.educational_category}`.\n\n")
        handle.write("## Conflict and context audit\n\n")
        handle.write("| variant | category | severity | state | detail |\n| --- | --- | --- | --- | --- |\n")
        for conflict in conflicts:
            handle.write("| {variant_id} | {category} | {severity} | {state} | {detail} |\n".format(**conflict))
        if not conflicts:
            handle.write("| none | INFO | CLEAR | CLEAR | no conflict row was detected by the educational rules |\n")
        handle.write("\n## Guardrails\n\n")
        handle.write("The point table is deliberately small and visible. It is not the ACMG/AMP or ClinGen framework, and no category should be used for patient care. Source database, submitter, review status, assertion criteria, condition, transcript, assembly, and licensing fields must be reviewed by a qualified curator before any real-world interpretation.\n")
    print(f"Audited {len(records)} evidence rows; category={summary.educational_category}; conflicts={len(conflicts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Collect variant-evidence audit artifacts into a cautious Markdown report."""

from __future__ import annotations

import csv
import sys
from pathlib import Path


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    if len(sys.argv) != 6:
        print("usage: collect_report.py EVIDENCE SUMMARY CONFLICTS PROVENANCE OUTPUT", file=sys.stderr)
        return 2
    evidence_path, summary_path, conflicts_path, provenance_path, output_path = map(Path, sys.argv[1:])
    evidence = read_tsv(evidence_path)
    summary = read_tsv(summary_path)
    conflicts = read_tsv(conflicts_path)
    provenance = provenance_path.read_text(encoding="utf-8")
    fixture = evidence[0].get("fixture_status", "UNKNOWN") if evidence else "UNKNOWN"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        handle.write("# Variant evidence interpretation audit\n\n")
        handle.write(f"**Release state:** `{fixture}`  \n**Interpretation state:** `EDUCATIONAL_SUMMARY_ONLY`\n\n")
        handle.write("> This artifact is an evidence-ledger audit, not a clinical classification, diagnosis, treatment recommendation, or laboratory report. It does not replace expert review.\n\n")
        if fixture in {"EDUCATIONAL_FIXTURE", "STUB"}:
            handle.write("## Fixture boundary\n\nThis run uses explicitly synthetic records. It does not represent a patient, a real ClinVar assertion, a pathogenic variant, a benign variant, or a biological conclusion.\n\n")
        handle.write("## Educational summary\n\n| variant | score | positive rows | negative rows | unresolved rows | category | status |\n| --- | ---: | ---: | ---: | ---: | --- | --- |\n")
        for row in summary:
            handle.write("| {variant_id} | {total_score} | {positive_rows} | {negative_rows} | {unresolved_rows} | {educational_category} | {status} |\n".format(**row))
        handle.write("\nThe score is a visible point audit over a deliberately small rule table. It is not the ACMG/AMP or ClinGen framework and must not be used for patient care.\n\n")
        handle.write("## Conflict and context ledger\n\n| variant | category | severity | state | detail |\n| --- | --- | --- | --- | --- |\n")
        if conflicts:
            for row in conflicts:
                handle.write("| {variant_id} | {category} | {severity} | {state} | {detail} |\n".format(**row))
        else:
            handle.write("| none | INFO | CLEAR | CLEAR | no conflict/context row detected |\n")
        handle.write("\n## Evidence provenance preview\n\n| variant | code | strength | direction | source database | source record | submitter | review status | assembly | transcript | condition |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        for row in evidence:
            handle.write("| {variant_id} | {evidence_code} | {strength} | {direction} | {source_database} | {source_record} | {submitter} | {review_status} | {assembly} | {transcript} | {condition} |\n".format(**row))
        handle.write("\n## Provenance\n\n```text\n" + provenance.rstrip() + "\n```\n\n")
        handle.write("## Interpretation guardrails\n\nClinVar classifications are submitted assertions, not an NCBI-calculated ground truth. Review status is context-dependent, and conflicts must remain visible. Consequence annotations must be interpreted with their assembly, transcript, cache/database release, plugins, and custom sources. A real-world result requires qualified curation and source-specific review before any clinical use.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

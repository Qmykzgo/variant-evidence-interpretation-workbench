#!/usr/bin/env python3
"""Emit a machine-readable conflict ledger from normalized evidence."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evidence.core import detect_conflicts, normalize_record
from evidence.io import read_records


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: assess_conflicts.py EVIDENCE.tsv OUTPUT.tsv", file=sys.stderr)
        return 2
    source, output = map(Path, sys.argv[1:])
    conflicts = detect_conflicts([normalize_record(record) for record in read_records(source)])
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as handle:
        fields = ["variant_id", "category", "severity", "state", "detail"]
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(conflicts)
    print(f"Recorded {len(conflicts)} conflict/context rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

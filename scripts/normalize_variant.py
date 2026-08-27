#!/usr/bin/env python3
"""Normalize variant-evidence rows without changing assembly or source identity."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evidence.core import normalize_record
from evidence.io import read_records, write_records


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: normalize_variant.py INPUT.tsv OUTPUT.tsv", file=sys.stderr)
        return 2
    source, output = map(Path, sys.argv[1:])
    records = [normalize_record(record) for record in read_records(source)]
    variant_keys = {(record.variant_id, record.assembly, record.chromosome, record.position, record.reference, record.alternate) for record in records}
    if len({record.variant_id for record in records}) > 1:
        print("warning: multiple variant identifiers are present; normalization preserves them as separate audit identities", file=sys.stderr)
    write_records(output, records)
    print(f"Normalized {len(records)} evidence rows across {len(variant_keys)} declared allele identities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Write a compact provenance record without exposing credentials or patient data."""

from __future__ import annotations

import hashlib
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: provenance.py EVIDENCE.tsv MODE OUTPUT.txt", file=sys.stderr)
        return 2
    evidence, mode, output = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "run_utc={utc}\nmode={mode}\npython={python}\nplatform={platform}\nevidence={evidence}\nevidence_sha256={checksum}\nnetwork_downloads=false\nprotected_patient_data=false\nremote_content_execution=false\n".format(
            utc=datetime.now(timezone.utc).isoformat(), mode=mode, python=sys.version.split()[0],
            platform=platform.platform(), evidence=evidence.name, checksum=sha256(evidence),
        ), encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

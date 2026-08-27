#!/usr/bin/env python3
"""Validate the public repository contract without executing clinical tools."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REQUIRED = [
    "README.md", "CONTRIBUTING.md", "CHANGELOG.md", "LICENSE", ".gitignore",
    "requirements.txt", "openclaw.plugin.json", "main.nf", "nextflow.config",
    ".github/workflows/validate.yml", "skills/variant-evidence-interpretation-workbench/SKILL.md",
    "skills/variant-evidence-interpretation-workbench/usage-guide.md", "tests/test_evidence.py",
]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = [f"missing required path: {path}" for path in REQUIRED if not (root / path).exists()]
    try:
        manifest = json.loads((root / "openclaw.plugin.json").read_text(encoding="utf-8"))
        if manifest.get("name") != "variant-evidence-interpretation-workbench":
            errors.append("plugin name must match the precise repository name")
        if not manifest.get("skills"):
            errors.append("openclaw.plugin.json must define skills")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid openclaw.plugin.json: {exc}")
    skill = root / "skills/variant-evidence-interpretation-workbench/SKILL.md"
    if skill.exists():
        content = skill.read_text(encoding="utf-8")
        for token in ("name:", "description:", "tool_type:", "primary_tool:", "## Version Compatibility", "## References", "## Related Skills"):
            if token not in content:
                errors.append(f"skill missing required token: {token}")
    tracked = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False).stdout.splitlines()
    if any(path.startswith("results/") and path != "results/.gitkeep" for path in tracked):
        errors.append("generated results must not be tracked")
    if any(path == "work" or path.startswith("work/") or path.startswith(".nextflow/") for path in tracked):
        errors.append("Nextflow work/cache files must not be tracked")
    if errors:
        print("REPOSITORY_INVALID")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("REPOSITORY_VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

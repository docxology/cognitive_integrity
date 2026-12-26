#!/usr/bin/env python3
"""Check root version metadata against the three part packages and changelog."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = (
    "cogsec_multiagent_1_theory",
    "cogsec_multiagent_2_computational",
    "cogsec_multiagent_3_practical",
)


def main() -> int:
    root_version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    match = re.search(r'(?m)^version:\s*"([^"]+)"', citation)
    if not match or match.group(1) != root_version:
        print(f"CITATION root version {match.group(1) if match else None!r} != {root_version!r}")
        return 1
    for part in PARTS:
        data = tomllib.loads((ROOT / part / "pyproject.toml").read_text(encoding="utf-8"))
        if data["project"]["version"] != root_version:
            print(f"{part} version {data['project']['version']!r} != {root_version!r}")
            return 1
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## [{root_version}]" not in changelog:
        print(f"CHANGELOG.md has no {root_version} release heading")
        return 1
    print(f"version={root_version} consistent across CITATION, parts, and CHANGELOG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

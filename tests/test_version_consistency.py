"""Check root CITATION/package version agreement with the three part packages."""

from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = (
    "cogsec_multiagent_1_theory",
    "cogsec_multiagent_2_computational",
    "cogsec_multiagent_3_practical",
)


def test_root_version_matches_part_packages_and_citation() -> None:
    root_version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    root_citation = re.search(r'(?m)^version:\s*"([^"]+)"', citation)
    assert root_citation and root_citation.group(1) == root_version
    for part in PARTS:
        data = tomllib.loads((ROOT / part / "pyproject.toml").read_text(encoding="utf-8"))
        assert data["project"]["version"] == root_version, part
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{root_version}]" in changelog


def test_generated_api_reference_is_current() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_api_docs.py"), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr

#!/usr/bin/env python3
"""Validate provenance of every tracked real-data artifact individually.

Each required file must either carry an inline ``data_origin`` (dict-shaped
artifacts) or a hash-bound ``<name>.provenance.json`` sidecar (list-shaped
artifacts such as ``full_evaluation_results.json``).  The expected origin is
checked per file: measured artifacts must declare ``real_pipeline`` while the
parametric ceiling artifact must declare ``parametric_simulation``.  Missing,
unknown, or hash-mismatched provenance fails the guard for that file.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

#: Expected declared origin per artifact filename.  Measured evidence uses
#: ``real_pipeline``; the parametric-simulation ceiling uses its distinct
#: simulation origin so it is not misrepresented as empirically measured.
EXPECTED_ORIGINS = {
    "full_evaluation_results.json": "parametric_simulation",
    "ablation_results.json": "real_pipeline",
    "colony_results.json": "real_pipeline",
    "cross_validation_results.json": "real_pipeline",
    "multi_seed_results.json": "real_pipeline",
}


def sidecar_path(path: Path) -> Path:
    return path.with_suffix(".provenance.json")


def expected_origin(path: Path) -> str:
    return EXPECTED_ORIGINS.get(path.name, "real_pipeline")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_file(path: Path) -> tuple[bool, str]:
    """Return (ok, message) for one required artifact."""
    if not path.is_file():
        return False, f"{path}: missing"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return False, f"{path}: unreadable JSON ({exc})"
    expected = expected_origin(path)
    if isinstance(payload, dict):
        origin = payload.get("data_origin")
        if not isinstance(origin, str) or not origin:
            return False, f"{path}: missing inline data_origin (expected {expected})"
        if origin != expected:
            return False, f"{path}: data_origin={origin!r}, expected {expected!r}"
        return True, f"{path}: inline data_origin={origin}"
    if isinstance(payload, list):
        sidecar = sidecar_path(path)
        if not sidecar.is_file():
            return False, f"{path}: list-shaped artifact requires provenance sidecar {sidecar.name}"
        try:
            meta = json.loads(sidecar.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return False, f"{path}: unreadable provenance sidecar ({exc})"
        if not isinstance(meta, dict):
            return False, f"{path}: provenance sidecar must be a JSON object"
        origin = meta.get("data_origin")
        if not isinstance(origin, str) or not origin:
            return False, f"{path}: provenance sidecar missing data_origin"
        if origin != expected:
            return False, f"{path}: sidecar data_origin={origin!r}, expected {expected!r}"
        recorded = meta.get("artifact_sha256")
        if not isinstance(recorded, str) or not recorded:
            return False, f"{path}: provenance sidecar missing artifact_sha256"
        actual = _sha256(path)
        if recorded.lower() != actual:
            return False, f"{path}: artifact_sha256 mismatch (sidecar {recorded}, actual {actual})"
        return True, f"{path}: sidecar data_origin={origin}, artifact_sha256 verified"
    return False, f"{path}: unsupported JSON payload type {type(payload).__name__}"


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    paths = [Path(a) for a in args] or [
        Path("output/data") / name for name in EXPECTED_ORIGINS
    ]
    failures = []
    for path in paths:
        ok, message = check_file(path)
        print(f"check-real-data: {message}", file=sys.stderr if not ok else sys.stdout)
        if not ok:
            failures.append(message)
    if failures:
        print(
            f"ERROR: {len(failures)} of {len(paths)} required artifact(s) failed "
            "provenance validation",
            file=sys.stderr,
        )
        print(
            "These files are git-tracked publication evidence. Restore them from git, or "
            "regenerate them with the real experiment scripts listed in REPRODUCE.md. "
            "Do NOT use 'make synthetic-data' in output/data/.",
            file=sys.stderr,
        )
        return 1
    print(f"check-real-data: {len(paths)} files present and provenance-verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

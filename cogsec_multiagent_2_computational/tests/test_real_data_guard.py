"""Regression tests for the 2026-12-24 per-file real-data provenance guard."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "check_real_data", ROOT / "scripts" / "check_real_data.py"
)
assert _SPEC is not None and _SPEC.loader is not None
guard = importlib.util.module_from_spec(_SPEC)
sys.modules["check_real_data"] = guard
_SPEC.loader.exec_module(guard)


def _write(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_real_artifacts_pass() -> None:
    paths = [ROOT / "output" / "data" / name for name in guard.EXPECTED_ORIGINS]
    assert guard.main([str(p) for p in paths]) == 0


def test_each_file_is_validated_individually(tmp_path: Path) -> None:
    good_dict = tmp_path / "ablation_results.json"
    _write(good_dict, {"data_origin": "real_pipeline"})
    assert guard.check_file(good_dict)[0] is True

    missing = tmp_path / "colony_results.json"
    assert guard.check_file(missing)[0] is False

    wrong_origin = tmp_path / "multi_seed_results.json"
    _write(wrong_origin, {"data_origin": "synthetic"})
    assert guard.check_file(wrong_origin)[0] is False

    no_origin = tmp_path / "cross_validation_results.json"
    _write(no_origin, {"k": 5})
    assert guard.check_file(no_origin)[0] is False


def test_list_artifact_requires_hash_bound_sidecar(tmp_path: Path) -> None:
    artifact = tmp_path / "full_evaluation_results.json"
    _write(artifact, [{"architecture": "x", "detection_rate": 0.5}])
    assert guard.check_file(artifact)[0] is False  # no sidecar

    sidecar = guard.sidecar_path(artifact)
    _write(sidecar, {"data_origin": "parametric_simulation"})
    assert guard.check_file(artifact)[0] is False  # missing hash

    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _write(sidecar, {"data_origin": "parametric_simulation", "artifact_sha256": digest})
    assert guard.check_file(artifact)[0] is True

    # Replacing the artifact breaks the recorded hash.
    _write(artifact, [{"architecture": "tampered", "detection_rate": 0.9}])
    assert guard.check_file(artifact)[0] is False

    # Wrong declared origin is rejected even with a matching hash.
    new_digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _write(sidecar, {"data_origin": "real_pipeline", "artifact_sha256": new_digest})
    assert guard.check_file(artifact)[0] is False


def test_main_fails_if_any_artifact_is_unprovenanced(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    good = tmp_path / "ablation_results.json"
    _write(good, {"data_origin": "real_pipeline"})
    bad = tmp_path / "full_evaluation_results.json"
    _write(bad, [{"x": 1}])
    assert guard.main([str(good), str(bad)]) == 1
    err = capsys.readouterr().err
    assert "failed provenance validation" in err
    assert "full_evaluation_results.json" in err

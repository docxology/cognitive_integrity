"""The real-data guard must reject every invalid required artifact.

Regression for the audit finding: the Makefile guard only required two of
the five files to declare ``data_origin: real_pipeline`` and ignored
list-shaped artifacts whose provenance lives in a hash-bound sidecar, so
``full_evaluation_results.json`` was never protected.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = str(_PROJECT_ROOT / "scripts")
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

check_real_data = importlib.import_module("check_real_data")

_REAL_FILES = (
    "ablation_results.json",
    "colony_results.json",
    "cross_validation_results.json",
    "multi_seed_results.json",
)
_PARAMETRIC_FILE = "full_evaluation_results.json"


def _write(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _valid_dataset(tmp_path: Path) -> Path:
    for name in _REAL_FILES:
        _write(tmp_path / name, {"data_origin": "real_pipeline", name: 1})
    artifact = tmp_path / _PARAMETRIC_FILE
    _write(artifact, [{"architecture": "x", "detection_rate": 0.5}])
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _write(
        tmp_path / "full_evaluation_results.provenance.json",
        {"data_origin": "parametric_simulation", "artifact_sha256": digest},
    )
    return tmp_path


def test_valid_dataset_passes(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    assert check_real_data.check(data_dir) == []
    assert check_real_data.main([str(data_dir)]) == 0


@pytest.mark.parametrize("missing", [*_REAL_FILES, _PARAMETRIC_FILE])
def test_any_missing_artifact_fails(tmp_path, missing):
    data_dir = _valid_dataset(tmp_path)
    (data_dir / missing).unlink()
    failures = check_real_data.check(data_dir)
    assert any(missing in failure and "missing" in failure for failure in failures)


def test_one_bad_measured_artifact_fails_even_when_others_are_valid(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    _write(data_dir / "ablation_results.json", {"data_origin": "synthetic_schema"})
    failures = check_real_data.check(data_dir)
    assert any("ablation_results.json" in failure for failure in failures)


def test_parametric_artifact_must_be_parametric_not_real(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    _write(data_dir / _PARAMETRIC_FILE, [{"data_origin": "real_pipeline"}])
    _write(
        data_dir / "full_evaluation_results.provenance.json",
        {"data_origin": "real_pipeline"},
    )
    failures = check_real_data.check(data_dir)
    assert any(_PARAMETRIC_FILE in failure for failure in failures)


def test_sidecar_hash_mismatch_fails(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    # Change the artifact bytes without updating the sidecar hash.
    _write(data_dir / _PARAMETRIC_FILE, [{"detection_rate": 1.0}])
    failures = check_real_data.check(data_dir)
    assert any("does not match" in failure for failure in failures)


def test_missing_sidecar_fails_for_list_artifact(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    (data_dir / "full_evaluation_results.provenance.json").unlink()
    failures = check_real_data.check(data_dir)
    assert any(_PARAMETRIC_FILE in failure for failure in failures)


def test_malformed_sidecar_fails(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    (data_dir / "full_evaluation_results.provenance.json").write_text(
        "{not json", encoding="utf-8"
    )
    failures = check_real_data.check(data_dir)
    assert any("unreadable provenance sidecar" in failure for failure in failures)

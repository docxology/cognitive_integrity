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
from contextlib import redirect_stderr
from io import StringIO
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


def _check(data_dir: Path, *, expected_status: int = 1) -> list[str]:
    """Exercise the guard with explicit file paths, as make check-real-data does."""
    expected = {
        _PARAMETRIC_FILE: "parametric_simulation",
        **dict.fromkeys(_REAL_FILES, "real_pipeline"),
    }
    assert check_real_data.EXPECTED_ORIGINS == expected
    paths = [str(data_dir / name) for name in expected]
    errors = StringIO()
    with redirect_stderr(errors):
        status = check_real_data.main(paths)
    assert status == expected_status, errors.getvalue()
    return errors.getvalue().splitlines()


def test_valid_dataset_passes(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    assert _check(data_dir, expected_status=0) == []


@pytest.mark.parametrize("missing", [*_REAL_FILES, _PARAMETRIC_FILE])
def test_any_missing_artifact_fails(tmp_path, missing):
    data_dir = _valid_dataset(tmp_path)
    (data_dir / missing).unlink()
    failures = _check(data_dir)
    assert any(missing in failure and "missing" in failure for failure in failures)


def test_one_bad_measured_artifact_fails_even_when_others_are_valid(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    _write(data_dir / "ablation_results.json", {"data_origin": "synthetic_schema"})
    failures = _check(data_dir)
    assert any("ablation_results.json" in failure for failure in failures)


def test_parametric_artifact_must_be_parametric_not_real(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    artifact = data_dir / _PARAMETRIC_FILE
    _write(artifact, [{"data_origin": "real_pipeline"}])
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _write(
        data_dir / "full_evaluation_results.provenance.json",
        {"data_origin": "real_pipeline", "artifact_sha256": digest},
    )
    failures = _check(data_dir)
    assert any(_PARAMETRIC_FILE in f and "parametric_simulation" in f for f in failures)


def test_sidecar_hash_mismatch_fails(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    # Change the artifact bytes without updating the sidecar hash.
    artifact = data_dir / _PARAMETRIC_FILE
    original = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _write(artifact, [{"detection_rate": 1.0}])
    changed = hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert original != changed
    failures = _check(data_dir)
    assert any(
        _PARAMETRIC_FILE in f and "artifact_sha256" in f and original in f and changed in f
        for f in failures
    )


def test_missing_sidecar_fails_for_list_artifact(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    (data_dir / "full_evaluation_results.provenance.json").unlink()
    failures = _check(data_dir)
    assert any(_PARAMETRIC_FILE in failure for failure in failures)


def test_malformed_sidecar_fails(tmp_path):
    data_dir = _valid_dataset(tmp_path)
    sidecar = data_dir / "full_evaluation_results.provenance.json"
    sidecar.write_text("{not json", encoding="utf-8")
    failures = _check(data_dir)
    assert any("unreadable provenance sidecar" in failure for failure in failures)

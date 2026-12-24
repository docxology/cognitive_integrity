"""The release scripts must resolve the post-migration manuscript config path.

Commit cef31b1 moved each part's manuscript tree to ``docs/manuscript``. The
DOI/Zenodo release tooling was missed and kept reading ``manuscript/config.yaml``,
which crashed only at release time. These tests pin the resolved path and
exercise the real tree so the regression cannot return silently.
"""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
PARTS = (
    "cogsec_multiagent_1_theory",
    "cogsec_multiagent_2_computational",
    "cogsec_multiagent_3_practical",
)


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


propagate_dois = _load("propagate_dois")
deposit_zenodo = _load("deposit_zenodo")


@pytest.mark.parametrize("part", PARTS)
def test_propagate_dois_resolves_docs_manuscript_config(part):
    path = propagate_dois._config_path(part)
    assert path == REPO / part / "docs" / "manuscript" / "config.yaml"
    assert path.is_file()


@pytest.mark.parametrize("part", PARTS)
def test_deposit_zenodo_resolves_docs_manuscript_config(part):
    path = deposit_zenodo._config_path(part)
    assert path == REPO / part / "docs" / "manuscript" / "config.yaml"
    assert path.is_file()


def test_propagate_dois_check_reads_every_part_config():
    assert isinstance(propagate_dois.pending_rewrites(), dict)


@pytest.mark.parametrize("part", PARTS)
def test_deposit_zenodo_config_reads_the_resolved_path(part, monkeypatch):
    fake_yaml = types.ModuleType("yaml")
    fake_yaml.safe_load = lambda text: {"text": text}
    monkeypatch.setitem(sys.modules, "yaml", fake_yaml)

    config = deposit_zenodo._config(part)

    assert config == {"text": deposit_zenodo._config_path(part).read_text(encoding="utf-8")}


@pytest.mark.parametrize("part", PARTS)
def test_deposit_zenodo_write_doi_reads_the_resolved_path(part):
    text = deposit_zenodo._config_path(part).read_text(encoding="utf-8")
    match = propagate_dois._PUBLICATION_DOI.search(text)
    assert match is not None

    # Dry-run rewrite exercises path resolution without touching the file.
    deposit_zenodo._write_doi(part, "10.5281/zenodo.99999999", execute=False)

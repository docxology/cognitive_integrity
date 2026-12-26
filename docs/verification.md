# Verification — cognitive_integrity

The repository contains three self-contained paper projects plus root series-integrity scripts and tests:

```bash
python -m pytest tests/ -q
cd cogsec_multiagent_1_theory && uv sync --locked && uv run pytest tests/ -q
cd cogsec_multiagent_2_computational && uv sync --locked && uv run pytest tests/ -q
cd cogsec_multiagent_3_practical && uv sync --locked && uv run pytest tests/ -q
```

Root `tests/` includes release-script, series-integrity, claim/numbers, and inventory checks; parts 1–3 carry 15, 79, and their own test suites. Each paper includes `scripts/verify_manuscript.py` and figure generators; the repository uses a shared v2.0 measurement layer as described in README. The docxology standard checker verifies docs/manuscript/API/versioning/CI metadata.

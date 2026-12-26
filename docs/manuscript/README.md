# Local trust-calculus assurance note

This directory is the program-level manuscript source for a bounded,
reproducible check of the existing theory trust module. It is a separate
assurance note, not a merged edition of the three-part series.

## Sections

| File | Role |
| --- | --- |
| [`00_abstract.md`](00_abstract.md) | Abstract |
| [`01_method.md`](01_method.md) | Trust-arithmetic fixture and method |
| [`02_results.md`](02_results.md) | Local numerical results |
| [`03_scope.md`](03_scope.md) | Scope, provenance, and limits |
| [`99_references.md`](99_references.md) | Generated reference list from `references.bib` |

Run [the local trust fixture](../verification/README.md) first. Its JSON and
figure are generated inputs for this paper. The
[publication inventory](MANUSCRIPT_STATUS.md) records the separate source trees
for the three-part Cognitive Integrity Program.

## Sub-editions

The three paper trees stay distinct; do not merge them into this wrapper.

| Part | Sub-edition tree | Status | Version DOI (from its `config.yaml`) |
| --- | --- | --- | --- |
| 1 — Formal Foundations | [`cogsec_multiagent_1_theory/docs/manuscript/`](../../cogsec_multiagent_1_theory/docs/manuscript/) | [`MANUSCRIPT_STATUS.md`](../../cogsec_multiagent_1_theory/docs/manuscript/MANUSCRIPT_STATUS.md) | `10.5281/zenodo.22134544` |
| 2 — Computational Validation | [`cogsec_multiagent_2_computational/docs/manuscript/`](../../cogsec_multiagent_2_computational/docs/manuscript/) | [`MANUSCRIPT_STATUS.md`](../../cogsec_multiagent_2_computational/docs/manuscript/MANUSCRIPT_STATUS.md) | `10.5281/zenodo.22134546` |
| 3+4 — Practical Guide + Applications | [`cogsec_multiagent_3_practical/docs/manuscript/`](../../cogsec_multiagent_3_practical/docs/manuscript/) | [`MANUSCRIPT_STATUS.md`](../../cogsec_multiagent_3_practical/docs/manuscript/MANUSCRIPT_STATUS.md) | `10.5281/zenodo.22134548` |

Each sub-edition carries its own numbered sections, `config.yaml`,
`preamble.md`, bibliography, and generated artifacts under that part's
`output/`. `cogsec_multiagent_2_computational/src/manuscript/` is Python
manuscript tooling, not authored source.

`docs/manuscript/` itself declares no DOI or venue in `config.yaml`; it is the
program-level local assurance note.

## Render the note

Start from a clean checkout in a directory named `cognitive_integrity` so the
validator can locate the combined PDF. Use the
[pinned Template source](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2) at
revision `87704feae0a4490ef7dad9c931d268e8c30273c2`.
Install the Template environment and put Pandoc, the matching
pandoc-crossref, XeLaTeX and BibTeX on PATH. From the project root, register
this checkout with Template.

```bash
export PROJECT_ROOT="$(pwd -P)"
export TEMPLATE_ROOT=/path/to/template
git -C "$TEMPLATE_ROOT" rev-parse HEAD
mkdir -p "$TEMPLATE_ROOT/projects/working"
ln -s "$PROJECT_ROOT" "$TEMPLATE_ROOT/projects/working/cognitive_integrity"
cd "$TEMPLATE_ROOT"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/cognitive_integrity
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/cognitive_integrity
```

The printed Template revision should match the pin above. Inspect
`output/pdf/cognitive_integrity_combined.pdf` and `output/web/index.html`
in the project checkout. Stage 04 writes the validation and provenance
reports under `output/reports/`.

## Standard record

`config.yaml` `files` lists the existing placeholder-free manuscript sections (`00_abstract.md`, `01_method.md`, `02_results.md`, `03_scope.md`, `99_references.md`) with `paper.version: 2.0.0`; the repository version aligns with `pyproject.toml`, `CITATION.cff`, and the `[2.0.0]` CHANGELOG heading.

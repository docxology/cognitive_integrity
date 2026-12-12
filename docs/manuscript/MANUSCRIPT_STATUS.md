# Manuscript status — Cognitive Integrity Program

- **Project:** cognitive_integrity
- **Repo type:** Publication-track research program with three self-contained sub-papers plus a program-level assurance note
- **Version:** 2026.12.12 (documentation standard; repo/edition versions below)
- **Revision:** `ddd7104a573f9a0599736b010c2ceaa88394bf2f` (`git rev-parse HEAD`)
- **Canonical status path:** `docs/manuscript/MANUSCRIPT_STATUS.md`
- **Program-level manuscript:** `docs/manuscript/`
- **Sub-editions:** `cogsec_multiagent_1_theory/docs/manuscript/`, `cogsec_multiagent_2_computational/docs/manuscript/`, `cogsec_multiagent_3_practical/docs/manuscript/`

## Repo type

Publication-track research program composed of THREE self-contained sub-projects,
each carrying its own complete `docs/manuscript/` tree. The program-level
`docs/manuscript/` tree is a separate bounded assurance note, not a merged
edition of the three sub-papers.

## Scope

This status covers the program-level assurance note and records the identities
of the three separately maintained sub-paper trees. It does not merge, replace,
or certify the sub-papers' own source, claims, or publication history. The
wrapper note is a finite local trust-calculus fixture; it is not a fourth
paper.

## Sub-editions

| Part | Tree | Version DOI (from that part's `config.yaml`) |
| --- | --- | --- |
| 1 — Formal Foundations | `cogsec_multiagent_1_theory/docs/manuscript/` | `10.5281/zenodo.22134544` |
| 2 — Computational Validation | `cogsec_multiagent_2_computational/docs/manuscript/` | `10.5281/zenodo.22134546` |
| 3+4 — Practical Guide + Applications | `cogsec_multiagent_3_practical/docs/manuscript/` | `10.5281/zenodo.22134548` |
| Program assurance note | `docs/manuscript/` | none declared in its `config.yaml` |

Each sub-paper keeps its own `config.yaml`, `preamble.md`, bibliography,
numbered sections, appendices, and `MANUSCRIPT_STATUS.md`. See
[`README.md`](README.md#sub-editions). `cogsec_multiagent_2_computational/src/manuscript/`
contains Python manuscript-tooling modules, not authored manuscript source.

## Evidence

Files checked: root `README.md` ("three-part manuscript series"), `AGENTS.md`,
`CHANGELOG.md`, `CITATION.cff`, the part-local `manuscript_verification.log` files, and the sub-project
directories `cogsec_multiagent_1_theory/docs/manuscript/`,
`cogsec_multiagent_2_computational/docs/manuscript/`,
`cogsec_multiagent_3_practical/docs/manuscript/` — each exists with section files.

Additional evidence for the program-level note:

- Local trust fixture: [`../verification/README.md`](../verification/README.md).
- Render recipe: [`README.md`](README.md#render-the-note).
- Statistics producer for Part II: `cogsec_multiagent_2_computational/scripts/run_statistical_analysis.py`.

## Published PDF identities

For version 2.0, each combined PDF below matches its tracked copy under that
part's `output/pdf/` byte for byte. Use the version DOI and filename together
when selecting a PDF. The Part 1 record also contains a separate PDF and TeX
file named `CogSec_MultiAgent_1_theory_DAF_Jan-28-2026`.

| Part | Version DOI | Combined PDF | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| 1 | `10.5281/zenodo.22134544` | `cogsec_multiagent_1_theory_combined.pdf` | 1,649,309 | `a97b33c3c41784f706276f714659a777d939cd07d3a07a03c52c3cd3fd5f222d` |
| 2 | `10.5281/zenodo.22134546` | `cogsec_multiagent_2_computational_combined.pdf` | 1,843,333 | `fc07cc3b24bc32d9da2d5b8fcac93b0a45d7f3996a91f0d6e55ffa016e97a787` |
| 3 | `10.5281/zenodo.22134548` | `cogsec_multiagent_3_practical_combined.pdf` | 1,389,206 | `442b7f052bd6f6da6a64f1f8ceb73a5cf06b9d45e0c2b377adff8b55f5e4cdad` |

These checks identify the deposited files. Fresh rendering and computational
reproduction require their own evidence.

## Program-level assurance note

The [local trust-calculus note](README.md) documents a finite mathematical
fixture against the theory module. The three separately maintained papers
above retain their own source, claims, and publication history. The local
note has its own numerical verification and rendered provenance.

## Publication decision

From `docs/manuscript/config.yaml`, the program-level note declares
`publication.repository_url` and `publication.repository_label` only: no DOI,
venue, volume, pages, or publication year. It makes no new deposit claim. The
three sub-paper DOIs above come from each part's own `config.yaml` and identify
the existing version 2.0 deposits; this status file invents no venue or DOI.

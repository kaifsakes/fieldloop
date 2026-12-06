# Templates

`scripts/scaffold.mjs` copies these into a project. Each document has one owner role.

| Template | Goes to | Owner | Stage |
|---|---|---|---|
| `PROJECT.md` | `docs/PROJECT.md` | loop-lead | 0 |
| `STATUS.md`, `STATUS_LOG.md` | `docs/` | loop-lead (all roles add rows) | all |
| `DECISIONS.md` | `docs/` | loop-lead | all |
| `CHECKPOINT.md` | `docs/checkpoints/<role>.md` | each role | all |
| `CONSTRAINTS.md`, `EMULATOR_SPEC.md`, `OPEN_QUESTIONS.md`, `HARDWARE_CHECKS.md`, `PHYSICS.md` | `docs/hardware/` | hardware-researcher | 1 |
| `PROTOCOL.md`, `DATA_FORMAT.md`, `golden_vectors.txt` | `docs/contract/` | firmware-engineer, app-engineer | 2 |
| `DATA_PROTOCOL.md`, `FIELD_SESSION.md`, `roster.csv` | `docs/data/` | loop-lead | 3 |
| `RESEARCH_LOG.md` | `research/` | pattern-researcher | 7 |
| `RUN_LOG.md`, `PREREG.md` | `research/` | validator | 7–8 |
| `RELEASE_MANIFEST.md` | `releases/<set>/MANIFEST.md` | emulator-engineer | 9 |
| `FIELD_REPORT.md` | `research/field/field_report_<campaign>.md` | field-analyst | 10 |
| `DESIGN_DOC.md` | `docs/design/<name>.md` | the authoring role | any (design-review) |
| `INTEGRATION_GUIDE.md`, `PRODUCTION_DATA_SPEC.md` | `docs/handover/` | emulator-engineer + loop-lead | 9b (handover) |
| `AUDIT.md` | `docs/AUDIT.md` | loop-lead | 0 (brownfield projects) |

Templates used later are also copied to `docs/templates/` in the project.

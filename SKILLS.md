# SKILLS.md: the fieldloop skills

Each skill lives in `skills/<name>/SKILL.md`. Invoke it as `/fieldloop:<name>`, or let the lead call it. Each one reads `docs/PROJECT.md` and `docs/STATUS.md` first, writes only its owner's paths, and ends by updating STATUS and its checkpoint.

| Skill | Stage | Lead role | Inputs | Outputs | Exit gate |
|---|---|---|---|---|---|
| `fieldloop` | 0 Spec and setup | loop-lead | The user's answers; datasheets folder | `docs/PROJECT.md`, scaffolded docs (`CLAUDE.md`, `AGENTS.md`, `SKILLS.md`, STATUS, checkpoints, templates), stage plan | The user approves `PROJECT.md` |
| `hardware-research` | 1 | hardware-researcher | Datasheets, application notes, papers | `docs/hardware/CONSTRAINTS.md`, `EMULATOR_SPEC.md`, `OPEN_QUESTIONS.md`, `HARDWARE_CHECKS.md` | Every detector-relevant question ANSWERED [DOC] or BENCH with a test; vendor examples identified for the emulator |
| `capture-system` | 2 | firmware-engineer + app-engineer | `PROJECT.md`, `CONSTRAINTS.md` | Logging firmware, capture/label app, `docs/contract/PROTOCOL.md` + `DATA_FORMAT.md` + golden vectors, OTA with rollback, bench scripts | Bench recording where device copy = app copy sample for sample; vectors byte-match both codebases; OTA and rollback seen on hardware; long soak and power checks passed |
| `data-protocol` | 3 | loop-lead + reviewer | `PROJECT.md`, capture limits | `docs/data/DATA_PROTOCOL.md`, `FIELD_SESSION.md` sheet, group roster with tuning/testing roles | The user approves; roles fixed before the first recording (R10) |
| `dashboard` | 4 | dashboard-engineer | First real recordings, `DATA_FORMAT.md` | Ingest with hashes, store, QA checks, viewer, daily report | The user's first real export imports, deduplicates and QA-checks with no manual fixes |
| `label-align` | 5 | dashboard-engineer | Recordings + the app's labels | Event proposer, versioned label-snapping rule, confirmed events, comparison views | Every event label confirmed on the signal; snapping rule version recorded |
| `emulator` | 6 | emulator-engineer | `EMULATOR_SPEC.md`, vendor examples | Encoder/decoder, bit-exact emulator, fast surrogate, parity test, `ASSUMPTIONS` list | Vendor examples byte-exact; parity test passes on randomised programs |
| `pattern-search` | 7 | pattern-researcher (+ validator scoring) | Confirmed events, tuning store, `CONSTRAINTS.md` | Event timelines, hypotheses, seeded grids, batch proposals, `RESEARCH_LOG.md`, leaderboard | Candidates scored under pre-registered rules; stop conclusion when R31 holds |
| `validate` | 8 | validator | Candidates, testing groups, holdout | Leave-one-group-out of the whole selection, finalists, the one-time holdout result, `RUN_LOG.md` entry | Finalists chosen before the holdout; holdout opened once on the user's go |
| `deploy` | 9 | emulator-engineer + firmware-engineer | Finalist set | Verified export (all formats + hash), release manifest, firmware/config bundle, OTA instructions for the user | Device reports the new hash; read-back OK; pre-campaign bench checklist and pilot passed; shadow plan written |
| `handover` | 9b | emulator-engineer + loop-lead | Release package, the integrator's hardware | `docs/handover/INTEGRATION_GUIDE.md` (every claim evidence-tagged, bench procedure with expected output), `PRODUCTION_DATA_SPEC.md` | The user approves both; the integrator's bench output matches |
| `field-verify` | 10 | field-analyst | Field sessions (device log + app labels) | Device-vs-emulator match, false alarms per hour with bounds, detection by event type and aftermath, misses by failing stage, hard negatives, field report | Device = emulator on every alarm, or HALT (L3) |
| `iterate` | 11 | loop-lead | Field report, research log | Decision: more data (and which), retune, architecture change or stop; updated tuning store; next-campaign plan | Decision recorded as `D<n>` with the evidence |
| `checkpoint` | any | any role | Current state | Rewritten `docs/checkpoints/<role>.md`, STATUS row, STATUS_LOG line | A fresh session can resume from STATUS + checkpoint alone |
| `design-review` | any | author + reviewer | A design doc revision | Review notes, sign-offs, approval line | The user approves revision N |

## How the skills chain

```
fieldloop ─► hardware-research ─► capture-system ─┬─► dashboard ─► label-align ─┐
                    │                             │                             ├─► pattern-search ⇄ validate ─► deploy (─► handover) ─► field-verify ─► iterate
                    └──────────► emulator ────────┘─────────────────────────────┘                                                         │
                                                                                                                                         │
                ▲───────────────────── data-protocol (more / different data) ◄───────────────────────────────────────────────────────────┤
                                                       pattern-search (retune) ◄─────────────────────────────────────────────────────────┘
```

`checkpoint` and `design-review` are used throughout.

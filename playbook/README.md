# The fieldloop playbook

This is the method. The skills in `skills/` execute it; the agents in `agents/` own its parts. The rules it keeps citing (`R1`–`R38`) are in [RULES.md](RULES.md). Only the user can waive a rule, for a named case, recorded as `D<n> WAIVER R<n>`.

The running example in every chapter is **PumpGuard**, a fictional project that detects dry-running water pumps. Every number about it is **illustrative**, made up to show the shape of a result, not measured. Short side examples come from glass-break detection (audio, int8 model) and cold-chain door-seal failure (slow signals, cloud-side rules).

## The loop on one page

```
 0 Spec ─► 1 Hardware research ─► 2 Capture system ─► 3 Data protocol ─► 4 Dashboard ─► 5 Label & align
                     │                                                                         │
                     └──────────────► 6 Emulator ◄─────────────────────────────────────────────┘
                                          │
                                          ▼
              7 Pattern search ⇄ 8 Validate ─► 9 Deploy ─► 10 Field verify ─► 11 Iterate ─┐
                     ▲                                                                     │
                     └──── retune ◄──────── more / different data (back to 3) ◄────────────┘
```

| # | Stage | One-line goal | Chapter | Skill | Owner | Gate in one line |
|---|---|---|---|---|---|---|
| 0 | Spec | Agree what "found" means before anything is built | [00-spec](00-spec.md) | `fieldloop` | loop-lead | User approves `docs/PROJECT.md` |
| 1 | Hardware research | Know exactly what the target can compute | [01-hardware-research](01-hardware-research.md) | `hardware-research` | hardware-researcher | Constraints + emulator spec; open questions answered or BENCH |
| 2 | Capture system | Record trustworthy, labelled data, and be able to update the device | [02-capture-system](02-capture-system.md) | `capture-system` | firmware-engineer, app-engineer | Device copy = app copy; vectors byte-match; OTA + rollback seen |
| 3 | Data protocol | Decide what to record, from whom, how much | [03-data-protocol](03-data-protocol.md) | `data-protocol` | loop-lead, reviewer | Protocol approved; roles fixed before first recording |
| 4 | Dashboard | Import, check and see every recording | [04-dashboard](04-dashboard.md) | `dashboard` | dashboard-engineer | First real export imports and QA-checks with no manual fixes |
| 5 | Label & align | Put each label on the event in the signal | [05-label-align](05-label-align.md) | `label-align` | dashboard-engineer | Every event label confirmed on the signal |
| 6 | Emulator | Run the deployed artifact, bit for bit, on the PC | [06-emulator](06-emulator.md) | `emulator` | emulator-engineer | Vendor examples byte-exact; parity test passes |
| 7 | Pattern search | Find a signature the target can run | [07-pattern-search](07-pattern-search.md) | `pattern-search` | pattern-researcher (+ validator) | Candidates scored under pre-registered rules |
| 8 | Validate | Get an honest number | [08-validate](08-validate.md) | `validate` | validator | Leave-one-group-out headline; holdout opened once |
| 9 | Deploy | Ship a verified, traceable artifact | [09-deploy](09-deploy.md) | `deploy` | emulator-engineer, firmware-engineer | Device reports the new hash; read-back OK |
| 9b | Handover | Let a third party run the detector and send back the data the loop needs | [09-deploy](09-deploy.md) §8 | `handover` | emulator-engineer, loop-lead | Integration guide + production data spec reviewed |
| 10 | Field verify | See it work (or not) in real life | [10-field-verify](10-field-verify.md) | `field-verify` | field-analyst | Device = emulator on every alarm; FA/h with bounds |
| 11 | Iterate | Decide what the next loop needs | [11-iterate](11-iterate.md) | `iterate` | loop-lead | Decision recorded with evidence |

Three chapters cover all stages:
- [12-team](12-team.md): running Claude as a team (modes, roles, loops L1–L6, STATUS, checkpoints, contracts, human gates).
- [13-pitfalls](13-pitfalls.md): a catalogue of failure patterns, with the rule each one produced.
- [14-python-or-rust](14-python-or-rust.md): the measured check that decides whether a PC-side kernel (emulator, surrogate, batch scorer, ingest) moves from Python to Rust.

## The five ideas everything else follows from

1. **The target decides the features.** Search only in the space the deployed hardware or runtime can compute, in its own numbers (R1, R2).
2. **The emulator is the measuring instrument.** Every score comes from a bit-exact copy of what will run on the device. The device then has to agree with it (R14, R27).
3. **The data is evidence, so treat it like evidence.** Content hashes, no gap bridging, QA gates, labels on the signal, roles fixed in advance (R6–R13).
4. **The number you quote must survive a new site.** Leave-one-group-out of the whole procedure, rules written before the run, holdout once, honest false-alarm bounds (R23–R26).
5. **The loop ends in the field and starts again there.** Field misses and false alarms become the next tuning data. Searching stops when the data, not the search, is the limit (R31).

## How to read this

- **Starting a project:** read this page, [00-spec](00-spec.md) and [12-team](12-team.md), then run `/fieldloop:fieldloop`.
- **Already have data:** read [04](04-dashboard.md) to [08](08-validate.md). You will probably have to go back to [01](01-hardware-research.md) first, because R1 bites people who skip it.
- **Reviewing someone's detector:** read [08-validate](08-validate.md), [10-field-verify](10-field-verify.md) and [13-pitfalls](13-pitfalls.md).

## Chapter shape

Every stage chapter has the same sections:

- **Goal:** what the stage is for.
- **Inputs:** what must exist before starting.
- **What to build / do:** concrete steps and checklists, independent of any particular technology.
- **Artifacts:** the generic design of the files and tools the stage produces.
- **Gate:** the exact evidence that ends the stage.
- **Claude vs human:** who does what.
- **Pitfalls:** fictional stories of what goes wrong.
- **Rules:** the rule IDs that apply.

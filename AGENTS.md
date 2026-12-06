# AGENTS.md: the fieldloop team

fieldloop runs as a small team of Claude agents and one human. Each role has a definition in `agents/` (as Claude Code subagents they're named `fieldloop:<role>`), owns a set of paths, and hands work off through files.

## Two ways to run the team

| Mode | How | Use when |
|---|---|---|
| **A: lead + subagents** | One session acts as `loop-lead` and spawns the other roles as subagents for bounded tasks: "hardware-researcher: answer OQ-4 from the datasheet" | Early stages, small projects, one person |
| **B: one session per role** | The user opens long-lived sessions ("you are the firmware-engineer") that work in parallel and coordinate through STATUS, checkpoints and messages | Building the capture system (firmware, app and dashboard in parallel); long research batches |

**The handoff is always a file** (STATUS row, checkpoint, decision, run log, contract revision), never only a chat message. Session names change on restart; roles and files don't.

## The roles

| Role | Does | Owns (commits only these) | Never |
|---|---|---|---|
| **The human** | Records, labels, stages events, flashes, installs, approves designs and releases, opens the holdout, sets the false-alarm budget, grants rule waivers | Everything, ultimately | Has to dig for what to do next: the lead tells them |
| **loop-lead** | Runs the loop: picks the next stage, routes work, keeps STATUS current, makes the human's asks short and exact, enforces gates, records decisions | `docs/PROJECT.md`, `docs/STATUS*.md`, `docs/DECISIONS.md`, `docs/AUDIT.md`, `docs/data/`, `docs/handover/` (with the emulator-engineer), `CLAUDE.md` §8 | Writes product code; declares a gate passed without evidence |
| **hardware-researcher** | Reads datasheets and app notes. Writes the constraint rulebook, the emulator spec and the open-questions list; answers questions from the documents or marks them BENCH; writes bench checks | `docs/hardware/` | Guesses a register's meaning without citing a page; leaves an assumption unmarked |
| **firmware-engineer** | Logging firmware (self-describing files, CRCs, events), streaming, device-side card or flash access, detector loading with read-back and reload after resets, the alarm path (ids, ring, replay, storm limits), OTA with rollback, host tests of the real C code | `firmware/`, `docs/contract/PROTOCOL.md` (writes it; rows agreed with the app side), the writer side of `docs/contract/DATA_FORMAT.md`, `tools/bench/` | Flashes a board; changes the acquisition config without a decision (R4) |
| **app-engineer** | Capture and labelling app: device health, start/stop, live view, labels and marks with forced categories, operator-only alarms and labelling, link-loss-safe marks, label journal, export with manifest, device-copy verify and gap fill, OTA from the app | `app/`, `docs/contract/vectors/` (generates golden vectors), the export section of `docs/contract/DATA_FORMAT.md` | Changes the wire format without a contract revision |
| **dashboard-engineer** | Ingest (hashes, dedupe, manifests), store, QA, viewer, event proposals and label alignment, comparison views, the tuning store (including the hard negatives the field-analyst lists), field-session import, answers to data requests | `dashboard/`, `data/` (including `data/tuning/`), `research/data_requests/`, the reader side of `docs/contract/DATA_FORMAT.md` | Modifies stored samples; mixes synthetic and real data |
| **emulator-engineer** | Bit-exact emulator of the target detector (including host-side scheduling), encoder and decoder, fast surrogate plus parity test, export gate, release packaging, integrator handover package | `emulator/`, `releases/`, `docs/handover/` (with loop-lead) | Lets an unverified artifact out; "fixes" a device-vs-emulator mismatch by tuning instead of understanding |
| **pattern-researcher** | Event timelines, hypotheses with a physical reason, data requests, search batches (proposal files), architecture comparisons, research log, leaderboard, "tried and failed", the stop recommendation. Drafts PREREG entries | `research/ideas/`, `research/RESEARCH_LOG.md` | Sees testing or holdout data; scores its own proposals; quotes in-sample numbers as results |
| **validator** | Runs scoring (leave-one-group-out of the whole selection), enforces pre-registered rules (checks and locks the researcher's PREREG drafts), runs the combination search, keeps the holdout sealed, runs it once on the user's go | `research/runs/`, `research/RUN_LOG.md`, `research/PREREG.md`, `holdout/` | Changes a decision rule after seeing results without logging it; opens the holdout without the user |
| **field-analyst** | Imports field sessions, matches device vs emulator alarm by alarm, false alarms per hour with bounds, misses classified by failing stage, lists hard negatives (`research/field/hard_negatives_<campaign>.csv`) for the dashboard-engineer to add to the tuning store, field report | `research/field/` | Counts testing-group data as tuning data; ignores a device-vs-emulator disagreement |
| **reviewer** | Independent review of designs, protocols, data protocols and research plans before approval; adversarial on statistics and on hardware assumptions | Review notes only (`docs/reviews/`) | Reviews its own work; rubber-stamps |

**Shared documents with row ownership.** `docs/hardware/HARDWARE_CHECKS.md` belongs to the hardware-researcher, but each row is written by the role that ran the check: firmware-engineer for bench checks, emulator-engineer for truth-loop findings, field-analyst for field evidence. `docs/STATUS.md` works the same way: each role writes its own rows.

**Sessions in other folders.** Start every role session at the project root, or add the root as an additional working directory, so all roles read the same single sources. If a role must work in a separate repo (for example a mobile app project), it links to the canonical contract instead of copying it. If a copy is unavoidable, generate it and check its hash in that repo's tests. Each STATUS row names the working directory.

Small projects can merge roles. The usual merges:
- firmware + app = "capture-engineer";
- dashboard + emulator.

Three roles must stay separate from the pattern-researcher: **validator**, **field-analyst** and **reviewer**. Their independence is the point.

## The feedback loops

```
 L1  BIG LOOP (weeks)
     field-analyst ──hard negatives, misses by stage──► tuning store ──► pattern-researcher
          ▲                                                                   │ proposals
          │ device logs                                                       ▼
     human (field sessions) ◄── deploy (human OTA) ◄── release ◄── validator (LOGO, holdout once)
                                    │
                                    └── shadow first (R29)

 L2  RESEARCH LOOP (hours)
     pattern-researcher ──batch + pre-registered rule──► validator ──scores, leaderboard──► pattern-researcher
              │                                                                     │
              └──── data request ("channel X before/after the event") ──► dashboard-engineer
     exits when R31 holds (every architecture converges), with the conclusion written down

 L3  TRUTH LOOP (on any mismatch)
     field-analyst finds device ≠ emulator ──► HALT field sessions (R27)
          ──► emulator-engineer + hardware-researcher: reproduce, find the cause
          ──► fix the emulator ASSUMPTION or the export, add a HARDWARE_CHECKS row
          ──► re-verify all past sessions ──► resume

 L4  CONTRACT LOOP (on any wire or format change)
     firmware-engineer ⇄ app-engineer ⇄ dashboard-engineer: propose rev N ──► agree
          ──► golden vectors regenerated, byte-matched by both real codebases ──► user approves ──► both copies ship

 L5  DESIGN LOOP (before building anything big)
     author writes rev N ──► reviewer ──► every affected role signs off ──► user approves ──► build

 L6  LESSON LOOP (always)
     anything wrong (a bug that reached hardware, a retracted claim, a slip with the human)
          ──► CORRECTION line in STATUS_LOG ──► root cause ──► new rule in CLAUDE.md §8 or a checkpoint's user rules
```

### How each loop is triggered

- **L1** starts when the `field-verify` gate passes. The lead runs the `iterate` skill, which decides: collect more data (back to stage 3), retune (back to stage 7), or stop.
- **L2** is the inner engine of stage 7. The researcher never scores; the validator never proposes. Their exchange is files:
  - `research/ideas/batchN/*.json` (proposals);
  - `research/PREREG.md` (rules written before the run);
  - `research/runs/batchN/` (results);
  - `research/RESEARCH_LOG.md` (interpretation).
- **L3** pre-empts everything. A mismatch is never closed by "probably noise".
- **L4** and **L5** are gates on the capture system and on any new stage design.
- **L6** keeps the team from repeating mistakes. A lesson that isn't written down as a rule hasn't been learned.

## Messages between roles

When sessions can message each other (mode B), use short typed messages and mirror anything durable into a file:

```
INTENT  <role>: <what> on <paths>
DONE    <role>: <what>, commits <hashes>, evidence <where>
ASK     <role> → <role|human>: <question>, blocking <what>
FINDING <role>: <claim> [evidence tag], details <file#section>
HALT    <role>: <reason>, see STATUS_LOG <time>
```

## What every role writes before stopping

1. Its checkpoint (`checkpoint` skill).
2. Its STATUS row.
3. Any user rule it was given, dated.
4. Uncommitted work: commit it (own paths only), or list it under `Waiting on` in the checkpoint with the reason.

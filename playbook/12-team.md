# 12. Running Claude as a team

The loop has four kinds of work: hardware, software, research and human. No single session holds all of it in context for weeks. fieldloop splits the work into **roles**, connects them with **files**, and keeps the human at the **gates**. This chapter explains how, and why each piece exists.

The roles, paths and loops are defined in `AGENTS.md`, and the session rules in `CLAUDE.md`, both at the project root. This chapter is the reasoning behind them.

## Two modes

| | Mode A: lead + subagents | Mode B: one session per role |
|---|---|---|
| Setup | One session is `loop-lead`; it spawns `fieldloop:<role>` subagents for bounded tasks | The user opens several long-lived sessions: "you are the firmware-engineer" |
| Good for | Stages 0, 1, 3; small projects; answering questions; reviews | Stage 2 (firmware, app and dashboard in parallel); long research batches (researcher + validator) |
| Context | The lead keeps the big picture; subagents keep the details out of it | Each session holds its own area deeply |
| Coordination | The lead reads subagent reports and writes STATUS | Files + short typed messages; the lead (or the user) routes |
| Risk | The lead's context fills up | Drift between sessions; renames |

A real project uses both: mode B to build the capture system, mode A for most other stages.

## Roles that must stay independent

- **pattern-researcher ≠ validator.** The one who proposes never scores. The researcher never sees testing or holdout data.
- **field-analyst ≠ pattern-researcher.** The one who measures the deployed set isn't invested in it.
- **reviewer ≠ author.** Reviews are adversarial by design.

Other roles may merge on small projects (firmware + app; dashboard + emulator).

## The six loops

### L1: big loop (weeks)

Field → field-analyst → tuning store → pattern-researcher → validator → release → human OTA → shadow → field. Each pass produces a decision `D<n>` (stage 11). Its job is to turn field reality into the next dataset.

### L2: research loop (hours)

```
pattern-researcher                         validator
  writes batchN proposals ───────────────►  scores (LOGO, parity-checked surrogate)
  + PREREG rule for the batch               writes results + leaderboard rows
  reads results ◄────────────────────────── 
  data request ──► dashboard-engineer
  next batch, or STOP (R31)
```

- The exchange is **files** (`research/ideas/batchN/`, `research/PREREG.md`, `research/runs/batchN/`, `research/RESEARCH_LOG.md`), so either side can be restarted.
- Make the scoring runner resumable (skip already-scored names) and give it a status file, so a long batch survives a session restart.
- The user sets the safeguards once; they then apply to every batch.

### L3: truth loop (on any mismatch)

A device-vs-emulator disagreement pre-empts everything:
1. HALT field sessions.
2. Reproduce on the bench.
3. Find the cause (hardware-researcher + emulator-engineer).
4. Fix the assumption or the export.
5. Add a `HARDWARE_CHECKS` row.
6. Re-verify every past session.
7. Resume.

It is never closed as "noise".

### L4: contract loop (on any wire or format change)

1. Propose a revision row (`| rev | change | why, with evidence |`).
2. The other sides agree.
3. Regenerate the golden vectors.
4. Both real codebases byte-match them.
5. The user approves.
6. Ship.

Device, app and dashboard never disagree about a byte, because there is one document and one vector file.

### L5: design loop (before building anything big)

1. The author writes revision N, with numbered requirements (FW-1…, APP-1…, DB-1…).
2. The reviewer reviews.
3. Every affected role confirms ("firmware confirmed rev 3").
4. The user approves ("APPROVED by the user, <date>: revision 3").
5. Build.

The review log stays in the document.

### L6: lesson loop (always)

A bug that reached hardware, a retracted claim, a slip with the human: each gets a `CORRECTION:` line, a root cause, and a rule. "Every flash needs a 'device idle' confirmation right before it" is a rule that came from one bad afternoon.

## The files that hold the team together

| File | What | Practice |
|---|---|---|
| `docs/STATUS.md` | One-page truth: Now rows (dated, signed by role), roles table, stage table, what's on the device (name, version, hash), risks | Update the "Updated" line on every edit. Move stale rows to the log. If it's more than a screen or two, it's too long |
| `docs/STATUS_LOG.md` | Append-only events with timestamps and hashes | `CORRECTION:` lines live here |
| `docs/checkpoints/<role>.md` | Resume file: NOW, Next, Waiting on, user rules (dated), commands, recovery | Rewrite, don't append; history goes to `<role>_history.md` |
| `docs/DECISIONS.md` | `D<n>`: Decision / Why / What it caught / Limits / Revisit if | One number per decision; never reuse a number |
| `docs/contract/*` | Protocol, data format, golden vectors | Single source; revision table |
| `research/*` | PREREG, RESEARCH_LOG, RUN_LOG, field reports | The research memory; resumable |

### Evidence tags (R34)

Every claim in these files carries a tag:
- `[VERIFIED-HW]`: seen on the device;
- `[SIM]`: emulator;
- `[DOC]`: datasheet;
- `[TUNED]`: from search;
- `[ASSUMPTION]`.

Integrators and reviewers read the tags first.

### Versioned artifact rows

Every STATUS line about a build names its version, commit, and the hashes (image, bundle, detector set). "What is on the device?" must have exactly one answer.

## Human gates (R32)

| Gate | Who | How Claude asks |
|---|---|---|
| Flash a board | Human | Exact command, "confirm the device is idle", what to check after |
| Install the app / OTA | Human | The bundle, its hash, what device info must show after |
| Approve a design or release | Human | Revision number, review summary, what changes |
| Open the holdout | Human | Finalists already named in PREREG; scorer validated on baseline |
| Record, label, stage events | Human | Session sheet, what is missing from coverage |
| Commit research batches (optional) | Human | Some users prefer research to stay uncommitted until they say so |

**Waivers.** Only the user can waive a rule, and only for a named case. Examples: switching the deployed set mid-campaign, skipping a bench check, going live without a shadow run. The lead records it as `D<n> WAIVER R<n>`, with:
- the scope (which devices, sessions, dates);
- the risk;
- what is lost (for example: comparability, so the field-analyst splits every analysis by detector hash).

No agent waives a rule on its own, and no agent silently deviates either. An unrecorded deviation is a bug that goes through L6.

The plugin ships two hooks:
- **SessionStart:** in a fieldloop project, reminds every session to start from `CLAUDE.md`, `PROJECT.md`, `STATUS.md` and its checkpoint; warns when STATUS is stale or a HALT is in effect; and after a context compaction tells the session to refresh its checkpoint.
- **PreToolUse human gate:** blocks flashing, installing, publishing and OTA commands from agent sessions (the agent hands the user the exact command instead), and seals `holdout/` against reads and writes unless the user has created `.fieldloop/holdout_open`.

## Context and usage limits (R35)

Long projects hit context and usage limits. Plan for it:
- **Checkpoint early:** before a long task, when context is around 80 % full, right after any context compaction, and before stopping. Use the `checkpoint` skill.
- A new session must be able to resume from `STATUS.md` plus its checkpoint alone. Test this occasionally by actually doing it.
- When usage is nearly exhausted, write the checkpoint and stop cleanly. Don't start a change you can't finish.
- Keep the hooks that enforce this **versioned with the project or plugin**, not only in one person's machine settings.

## Shared-tree protocol (R36)

When several sessions work in one git working tree:
1. `INTENT <role>: <what> on <paths>`.
2. `git pull --ff-only`. No stash, no force, no rebase of others' work.
3. Commit with explicit paths only.
4. `DONE <role>: <hashes>`.
5. Prefix commit subjects with the role, consistently: `fw:`, `app:`, `dash:`, `emu:`, `research:`, `docs:`.

## What went wrong in practice, and how fieldloop's design answers it

These are generic patterns from running multi-session Claude projects.

| Problem | What it looked like | fieldloop's answer |
|---|---|---|
| **Stale STATUS** | The header said "updated" weeks ago, while the Now rows were current; old "Next" sections never removed; stale test counts | STATUS is one page; the `checkpoint` skill rewrites the header and moves stale rows to the log |
| **Session renames** | Auto-generated session names changed on every restart; every file said "confirm the name first" | Address **roles**, not session names. Names only appear in the log |
| **Role drift** | The PM role faded away; later a worker session became the de facto lead with no doc saying so | `loop-lead` is a named role in AGENTS.md; if the user changes who leads, it's a decision `D<n>` |
| **Duplicated docs** | The protocol was kept in two places, kept in sync by a script; one fact was restated in 4–6 files, so one update touched them all | Single sources (`PROJECT.md`, `contract/`, `CONSTRAINTS.md`); other files link, never copy |
| **Decision numbering** | Two decisions with the same number | `D<n>` is appended by the lead only, and the lead checks the last number before appending |
| **The hook lived outside the repo** | The usage checkpoint rule was "hook-enforced", but the hook wasn't versioned and was lost with the machine | The SessionStart and human-gate hooks ship in the plugin; the checkpoint rule (80 % and after compaction) is in `CLAUDE.md` |
| **Premature PASS** | Claims retracted after the device copy disagreed | Gates need named evidence; `CORRECTION:` is normal and expected |
| **Coordination slip with the human** | A flash approved "when ready" happened during a live session | Gates are asked at the moment of action, with a fresh confirmation |

## Starting a team

1. Mode A: run `/fieldloop:fieldloop`. The lead plans and tells you which roles to start.
2. Mode B, for stage 2, open three sessions:
   - "You are the firmware-engineer. Read CLAUDE.md, then STATUS, then your checkpoint."
   - The same for app-engineer.
   - The same for dashboard-engineer.
3. Keep the lead session for routing and STATUS. Or, if you prefer to route yourself, say so. That is a decision too.

# CLAUDE.md: fieldloop operating manual

This project runs the **fieldloop** research loop: real sensor data, then a pattern, then a detector on the target hardware, then field-verified evidence, then more data. Every Claude session in this project follows this file. The method is in `docs/fieldloop/` (copied from the plugin's `playbook/` at setup). The rules, `R1`–`R38`, are in `docs/fieldloop/RULES.md`; cite them by ID.

## 1. Start of every session

1. **Find your role.** Either the user names it ("you are the firmware-engineer"), or you are the lead (`loop-lead`) by default. Roles are listed in `AGENTS.md`.
2. **Read, in order:**
   - `docs/PROJECT.md`: the spec card (system, target pattern, success metric, human gates);
   - `docs/STATUS.md`: where the loop stands, who owns what, and what's next;
   - `docs/checkpoints/<your-role>.md`: your resume file.
   
   Don't read more until you need it.
3. **Tell the user** your role and the one-line state from STATUS. Then continue from your checkpoint's `Next`.

If `docs/PROJECT.md` doesn't exist, the project isn't set up yet. Run the `fieldloop` skill.

## 2. The loop

| # | Stage | Skill | Owner | Exit gate |
|---|---|---|---|---|
| 0 | Spec | `fieldloop` | loop-lead | `PROJECT.md` approved by the user |
| 1 | Hardware research | `hardware-research` | hardware-researcher | `CONSTRAINTS.md` + `EMULATOR_SPEC.md` + open questions answered or marked BENCH |
| 2 | Capture system | `capture-system` | firmware-engineer, app-engineer | Device-vs-app copy identical on a bench recording; golden vectors byte-match; OTA with rollback works; long soak and power checks passed |
| 3 | Data protocol | `data-protocol` | loop-lead, reviewer | `DATA_PROTOCOL.md` approved: classes, confusers, groups, tuning/testing roles, amounts |
| 4 | Dashboard | `dashboard` | dashboard-engineer | Import with hashes, QA, viewer working on the user's first real recording |
| 5 | Label & align | `label-align` | dashboard-engineer | Every event label snapped onto the signal and confirmed |
| 6 | Emulator | `emulator` | emulator-engineer | Vendor examples reproduced byte for byte; fast-vs-exact parity test passes |
| 7 | Pattern search | `pattern-search` | pattern-researcher, validator | Candidates logged with pre-registered rules |
| 8 | Validate | `validate` | validator | Leave-one-group-out headline; finalists chosen; holdout opened once (user's go) |
| 9 | Deploy | `deploy` (+ `handover` for third parties) | emulator-engineer, firmware-engineer | Export verified; release manifest; pre-campaign bench checklist and pilot passed; OTA by the user; device reports the new hash |
| 10 | Field verify | `field-verify` | field-analyst | Device = emulator on every alarm; false alarms per hour with bounds; misses classified |
| 11 | Iterate | `iterate` | loop-lead | Hard negatives in the tuning store; retune decision recorded; loop back to 3 or 7 |

Stages overlap: the dashboard can start while the app is in progress. **Gates don't overlap.** Never claim a stage is done without its gate evidence, and say what the evidence is.

## 3. Non-negotiables

These are the rules that most often get broken. All of them are in `docs/fieldloop/RULES.md`.

- **R1/R2:** never propose a feature, threshold or timer the target can't compute exactly as stated in `docs/hardware/CONSTRAINTS.md`. Give every threshold both in engineering units and as its exact stored value.
- **R7:** never interpolate, resample or filter stored data. Gaps stay gaps.
- **R12:** labels go on the event in the signal, not on the button press.
- **R14–R17:** scores come only from the bit-exact emulator or a parity-tested surrogate. No artifact is exported unless verified, and every artifact carries its hash.
- **R23–R26:**
  - the headline result is leave-one-group-out;
  - in-sample numbers are labelled "screening";
  - decision rules are written before the run;
  - the holdout is looked at once, on the user's go;
  - false alarms are reported per exposure hour with Poisson bounds.
- **R27:** if the device and the emulator disagree, stop field sessions and find out why.
- **R32:** you never flash, install, publish, open the holdout or approve your own design. Give the user the exact command and wait.
- **R38:** during field sessions, alarms go to the operator, not to the person being measured, unless the protocol says otherwise.
- **R34:** tag claims `[VERIFIED-HW]`, `[SIM]`, `[DOC]`, `[TUNED]` or `[ASSUMPTION]`. If you were wrong, write `CORRECTION:` in `docs/STATUS_LOG.md` and say so to the user.

## 4. Shared state and ownership

- **Single sources:**
  - `docs/PROJECT.md`: spec;
  - `docs/contract/PROTOCOL.md`: bytes between device, app and dashboard;
  - `docs/contract/DATA_FORMAT.md`: files on disk;
  - `docs/hardware/CONSTRAINTS.md`: what the target computes.
  
  Don't copy their content into other files. Link to them.
- **Ownership by path (R36):** see the table in `AGENTS.md`. Commit only your own paths, with explicit `git add <paths>`, never `git add -A`.
- **Shared-tree protocol**, when several sessions share one working tree:
  1. Announce `INTENT: <what, which paths>` (to the lead, or in STATUS).
  2. `git pull --ff-only`. Never stash or force anything.
  3. Commit with explicit paths.
  4. Report `DONE: <commit hashes>`.
- **Contract changes** (`PROTOCOL.md`, `DATA_FORMAT.md`):
  1. Propose a new revision row (`| rev | change | why, with evidence |`).
  2. The other side agrees.
  3. The user approves.
  4. The golden vectors are regenerated and byte-matched by both sides in the same change.
- **Decisions** that constrain later work go in `docs/DECISIONS.md` as `D<n>`, with Decision / Why / What it caught / Limits / Revisit if.

## 5. STATUS, log, checkpoints (R35)

- **`docs/STATUS.md`:** one page. A `Now` block of dated rows, each signed by role, plus a roles table, a stage table, risks, and the artifacts currently on the device (name, version, hash).
  - Keep it current. Move stale rows to `docs/STATUS_LOG.md`.
  - Update the "Updated" line whenever you edit it.
- **`docs/STATUS_LOG.md`:** append only, one line per event, `YYYY-MM-DD HH:MM: <event, with hashes>`. Corrections go here too.
- **`docs/checkpoints/<role>.md`:** your resume file. Sections: `NOW`, `Next`, `Waiting on`, `Rules from the user (dated)`, `Commands`, `Recovery`.
  - Rewrite it, don't append: history goes to `<role>_history.md`.
  - Write it before any long task, when your context is about 80 % full, **right after a context compaction** (the session-start hook reminds you), and before you stop.
  - Run the `checkpoint` skill to do this consistently.

## 6. Working with the user

- **The user records, labels, flashes, installs, approves and opens the holdout.** Make each of those a short, explicit ask:
  - what to do;
  - the exact command;
  - what you'll check afterwards;
  - what it unblocks.
- **Rules the user gives you** go into your checkpoint under "Rules from the user (dated)". If they apply to everyone, they also go in `docs/STATUS.md`.
- **For design documents,** use the `design-review` skill: revision, reviewer pass, sign-offs, then the user's approval. Nothing is built from an unapproved design, except throwaway spikes labelled as such.
- **Rule waivers come only from the user.** If the user wants to break a rule for a good reason, record `D<n> WAIVER R<n>` (scope, risk, what is lost) before acting. Never deviate silently, and never waive a rule yourself.
- **Give recommendations, not surveys.** When you stop searching (R31), say why and which data would move the result.

## 7. Agents and skills

- `AGENTS.md`: who does what, which paths each role owns, and the feedback loops between roles.
- `SKILLS.md`: what each skill does, its inputs and outputs, and its exit gate.
- `docs/templates/`: templates used later (design doc, release manifest, field report, integration guide, production data spec, audit, checkpoint).

The lead can work in one session and spawn the other roles as subagents, or the user can run one long-lived session per role. Either way, roles hand off through the files above, never only through chat.

## 8. Project-specific rules

<!-- The fieldloop skill fills this section from docs/PROJECT.md: hardware quirks, tool paths, forbidden commands, the user's standing rules. Keep it short; link to docs. -->

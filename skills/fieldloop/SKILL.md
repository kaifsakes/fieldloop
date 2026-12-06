---
name: fieldloop
description: Start or resume a fieldloop project, a research loop from datasheets to field-verified firmware for any sensor, controller, app or data format. Interviews the user for the system and the target pattern, writes docs/PROJECT.md, scaffolds CLAUDE.md, AGENTS.md, SKILLS.md, STATUS, checkpoints and templates, and proposes the stage plan with human gates. Use when the user wants to find a pattern in real sensor data and deploy a detector to hardware, or says "set up fieldloop".
---

# fieldloop: set up or resume

The plugin root is two directories above this skill's base directory. It holds `CLAUDE.md`, `AGENTS.md`, `SKILLS.md`, `playbook/`, `templates/` and `scripts/scaffold.mjs`.

## If `docs/PROJECT.md` already exists
This is a resume. Act as `loop-lead`:
1. Read `CLAUDE.md`, `docs/PROJECT.md`, `docs/STATUS.md` and `docs/checkpoints/loop-lead.md`.
2. Report the state and the next stage.
3. Stop there unless the user asks for more.

## Otherwise: set up a new project

### 1. Tell the user what will happen (3 lines)
- what you'll ask;
- what you'll create;
- that nothing touches hardware without them.

### 2. Interview
Ask in small batches, using AskUserQuestion where the options are clear. Accept "don't know yet" and record it as an open question. You need:

| Topic | What to capture |
|---|---|
| **Goal** | The pattern or event in plain words. Why it matters. What happens when it's detected: alert, log, actuation; one tier or several (a prompt, then escalation); who is alerted; a cancel window. Latency requirement |
| **Success metric** | Detection target and **false-alarm budget per unit of exposure** (per hour, per device-day, per machine-week). The cost of a miss vs a false alarm |
| **Sensors** | Part numbers, channels, ranges, sample rates; what's fixed vs configurable |
| **Controller / detector target** | Where the detector will run: on-sensor engine, MCU fixed-point code, DSP block, small NN, gateway or cloud rules. Part numbers |
| **Data path** | How data leaves the device (BLE, Wi-Fi, LoRa, cellular, USB, SD card), local storage, OTA capability |
| **Capture app** | Phone, desktop or web. Who operates it (researcher, technician, participant). Labelling needs |
| **Data format** | Existing formats to keep, or "design one" |
| **Groups** | The natural unit that must be held out: subject, site, machine, room, vehicle. How many are realistic |
| **Positives and confusers** | Event types, and everyday things that look similar |
| **Constraints** | Ethics or consent, safety, privacy, budget, timeline, what the user can stage vs only observe |
| **People and tools** | Who records, who flashes, the OS, toolchains already installed |
| **Documents** | Datasheets, app notes, papers. Ask the user to put them in `docs/hardware/datasheets/` |

### 3. Scaffold
Run:
```
node "<plugin root>/scripts/scaffold.mjs" .
```
It copies the files below and never overwrites; it lists what it skipped:
- `CLAUDE.md`, `AGENTS.md`, `SKILLS.md`;
- the playbook into `docs/fieldloop/`;
- the templates into `docs/` and `research/`;
- the empty working folders.

If the project already had a `CLAUDE.md`, the script writes `CLAUDE.fieldloop.md`. Merge it in with the user's OK.

### 3b. Brownfield? Audit first
If the folder already has code or documents, fill `docs/AUDIT.md` from `docs/templates/AUDIT.md` (Keep / Refactor / Delete / Create, per file, with owner role and reason). Nothing is deleted unless it's listed. The user approves; record it as a decision.

### 4. Write `docs/PROJECT.md`
Fill the scaffolded template from the interview. Give every unknown an `OQ-<n>` in `docs/hardware/OPEN_QUESTIONS.md` or an item under "Undecided" in PROJECT.md.

### 5. Fill `CLAUDE.md` §8 (project-specific rules)
- tool paths;
- which commands only the user runs;
- the OS;
- standing rules the user gave.

### 6. Propose the stage plan
Write it in `docs/STATUS.md`:
- stages 0–11 with owners;
- which can run in parallel;
- the human gates marked;
- the first three concrete next steps.

Recommend a team mode:
- **A** (lead + subagents) to start;
- **B** (one session per role) once firmware, app and dashboard are built in parallel.

### 7. Gate
Ask the user to approve `docs/PROJECT.md`. Record the approval line in it and as `D1` in `docs/DECISIONS.md`.

### 8. Next
Hand off to `hardware-research`. Spawn `fieldloop:hardware-researcher` with the datasheet paths.

## Done when
- `PROJECT.md` is approved;
- STATUS shows the plan;
- every role has a checkpoint file;
- the user knows the next human step.

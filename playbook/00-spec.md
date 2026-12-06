# 0. Spec

**Skill:** `fieldloop` · **Owner:** loop-lead · **Output:** `docs/PROJECT.md` (scaffolded from the plugin's `templates/PROJECT.md`)

## Goal

Agree, in writing, what the project is trying to find, on what hardware, and what "good enough" means. Do this before any code exists. Most later arguments ("is 2 false alarms a day acceptable?", "does a self-clearing air lock count?") are cheaper to settle here.

## Inputs

- The user's description of the system and the pattern.
- Datasheets, application notes and papers, in `docs/hardware/datasheets/`.
- Any existing firmware, app or data. Record what exists; don't assume it is right (see *Brownfield start* below).

## What to do

Interview the user. Ask one group of questions at a time, give a recommended answer where there is a sensible default, and write the answers into the spec card.

### The spec card (`docs/PROJECT.md`)

| Section | Questions | PumpGuard (illustrative) |
|---|---|---|
| **Pattern** | What event? What is it *not*? What happens before it and after it? | Dry run: the pump keeps running with no water. Not: normal stop, closed discharge valve, voltage sag |
| **On detection** | What exactly happens? Tiers (a quiet prompt first, then escalation)? Who is alerted: the operator, the site owner, the person being measured? Is there a cancel window, and how long? | Tier 1: technician app prompt "pump dry?" with a 30 s cancel window. Tier 2: stop the pump and notify the site owner. The site's staff are not alerted during field campaigns (operator-only, R38) |
| **Why it matters** | What does a detection trigger? What does a miss cost? What does a false alarm cost? | Stop the pump within 10 s to save the seal. A miss costs about €400 in seals. A false alarm means a site visit |
| **Success metric** | Detection rate on which event types; false-alarm budget per *exposure* unit | ≥ 80 % of dry runs detected; ≤ 1 false alarm per pump-week of running |
| **Latency** | Time from event start to alarm | ≤ 10 s |
| **Sensors** | Part numbers, channels, ranges, mounting | PMX-40 power monitor: I_rms, P_active, PF, plus a pressure transducer on its AUX ADC |
| **Detector target** | Where the detector will run: on-sensor engine, MCU fixed-point C, DSP block, int8 model, gateway or cloud rules | The PMX-40's on-chip event sequencer |
| **Controller** | MCU, storage, power, update path | ESP32-class MCU, SD card, mains-powered, A/B OTA over Wi-Fi |
| **Link and collection device** | How data leaves the device; what collects it; who operates it | BLE to a technician's Android phone; Wi-Fi uplink later |
| **Groups** | The natural unit of independence: subject, site, machine, room, unit | Site (one pump installation) |
| **Exposure unit** | What a false-alarm rate is "per" | Pump running hours |
| **Constraints** | Privacy, safety, budget, schedule, regulatory | No customer data beyond site ID; technicians stage dry runs only with the pump-protection relay armed |
| **Human gates** | Who flashes, installs, approves, opens the holdout | Lead engineer flashes and approves; technicians record |
| **Existing assets** | Code, data, prior detectors | An older fixed-current-threshold relay (the baseline) |
| **Out of scope** | What this loop will not attempt | Predicting bearing wear |

### Checklist

- [ ] The pattern is defined by **what happens around it**, not only at it. Most separable signatures live in the before and after (see [07](07-pattern-search.md)).
- [ ] The confusers are named. If none can be named, the false-alarm budget can't be tested.
- [ ] The false-alarm budget is per exposure unit (per running hour, per home-night, per container-day), not "per test".
- [ ] The group unit is named, and there will be enough groups: at least 4–6 for tuning, 2 or more for testing, and 1 held out. Fewer means the validation numbers will have very wide bounds; say so now.
- [ ] The detector target is chosen, or there is a short list with a decision date. Stage 1 depends on it.
- [ ] The human gates are listed by name.
- [ ] The user approves the card. Record the approval line with a date.

### Brownfield start

If code or data already exist, audit them before planning:

1. Fill `docs/AUDIT.md` from `docs/templates/AUDIT.md`: one row per file or folder, with **Keep / Refactor / Delete / Create**, and a reason. Nothing gets deleted unless it appears in the table.
2. Note existing data that can't be trusted (unknown sample rate, missing labels, filtered or resampled values, R7) and decide whether it enters the dataset at all.
3. Record the audit's outcome as a decision.

## Scaffold

After approval, the `fieldloop` skill:

1. Copies `CLAUDE.md`, `AGENTS.md` and `SKILLS.md` to the project root, the playbook to `docs/fieldloop/`, and fills in `CLAUDE.md` §8 (project-specific rules).
2. Creates the project documents from the plugin's templates:
   - `docs/PROJECT.md`, `docs/STATUS.md`, `docs/STATUS_LOG.md`, `docs/DECISIONS.md`;
   - `docs/checkpoints/<role>.md` for all ten roles (unused roles just stay empty);
   - `docs/hardware/`, `docs/contract/`, `docs/data/` and `research/` documents;
   - `docs/templates/` for the documents written later (DESIGN_DOC, RELEASE_MANIFEST, FIELD_REPORT, CHECKPOINT, INTEGRATION_GUIDE, PRODUCTION_DATA_SPEC, AUDIT);
   - empty `releases/`, `holdout/` and code folders.
3. Writes the first STATUS rows: the stage plan, the roles in use (merged or separate), and the first asks to the user.
4. Records `D1`: the user's approval of `docs/PROJECT.md`.
5. Records the detector target choice as its own decision (usually `D2`), with what would make you revisit it. If the target is still open, record the short list and the decision date.

## Choosing a detector target

The target shapes everything after stage 1. Typical options:

| Target | Strengths | Costs | Emulator effort |
|---|---|---|---|
| On-sensor state machine or sequencer | Near-zero MCU power; always on | Tiny programs; few thresholds; odd number formats | Medium: interpret the program bytes |
| MCU fixed-point C | Flexible; any feature you can afford | MCU awake; power | Low: compile the same C for the PC |
| DSP or filter block on the chip | Cheap spectral features | Fixed structures | Medium |
| int8 neural net on the MCU or an NPU | Rich patterns | Data hungry; harder to explain | Medium: reference int8 kernels, same rounding |
| Gateway or cloud rules | Unlimited compute; easy updates | Latency, connectivity, cost | Low: same code both sides |

Glass-break (side example): the target is an int8 model on the MCU, fed by a fixed-point log-mel front-end, so the emulator is the same C front-end plus reference int8 kernels. Cold-chain (side example): the target is rules in the cloud, so the "emulator" is the production rule engine run on recorded uplinks.

## Gate

`docs/PROJECT.md` exists, every section is filled or explicitly "unknown, decided by <date>", and it carries the user's approval line.

## Claude vs human

| Claude (loop-lead) | Human |
|---|---|
| Interviews, proposes defaults, writes the card, scaffolds, plans | Answers, decides the budget and gates, approves |

## Pitfalls

- **"Detect dry runs" with no budget.** Every detector looks good until the false-alarm rate has a unit. PumpGuard's first draft said "low false alarms". The reviewer asked "per what?", and the answer, per pump-week of running, decided how many running hours the data protocol needed.
- **The group unit chosen too late.** Without it, recordings were named by date, not site, and two sites' data had to be re-attributed by hand.
- **A target picked after the search.** A different (fictional) team found a beautiful spectral feature, then learned their sequencer can't compute spectra. That is R1.

## Rules

R1, R10, R32, R34, R38.

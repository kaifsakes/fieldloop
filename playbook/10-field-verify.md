# 10. Field verify

**Skill:** `field-verify` · **Owner:** field-analyst · **Outputs:** `research/field/`: device-vs-emulator match, false alarms per hour with bounds, detection by type and aftermath, misses by failing stage, hard negatives, field report

## Goal

Find out what the detector does in real life, and whether the device does exactly what the emulator says. The second question comes first: if they disagree, nothing else in the report can be trusted (R27).

## Inputs

- Field sessions (stage 3's session sheet): the device log (the source of truth), the app's export with labels file and journal.
- The deployed set's hash, and its export from `releases/`.
- The pre-registered analysis plan (stage 3 / `research/PREREG.md`).

## What to do

### 1. Import

Import each session (device log + app export) into the field store, matched by session ID. Check the set hash in the log header against the release. **Refuse unknown hashes.**

### 2. Device vs emulator (R27)

1. Find the **detector-enable spans** from the detector-state events in the device log (`running`, `reloaded`, `stopped`, `load-failed`, `storm`, each with its sample index). Each enable or reload starts the emulator from reset. A sensor reset without a `reloaded` event is itself a finding.
2. Replay the raw samples through the bit-exact emulator running the released bytes.
3. Match each device alarm to an emulator alarm, one to one, within `[idx − window + off_lo, idx + 1 + off_hi]`. Measure the offsets: they should be a narrow, explained range (for example −1…+2 ticks).
4. **Exclude**, with logged reasons: settling time after buffer overruns, alarm storms, detector-off spans.
5. Report `matched`, `device_only`, `emulator_only` and an offset histogram, per program.

Any unexplained `device_only` or `emulator_only` → **HALT** new field sessions (loop L3, [12](12-team.md)). The emulator-engineer and hardware-researcher reproduce it, update `ASSUMPTIONS`, add a `HARDWARE_CHECKS` row, and re-verify every past session.

PumpGuard (illustrative): the first field week matched 31/31 alarms for P1 and P2, but P3 showed 2 emulator-only alarms. Cause: the chip compares `>` where the emulator assumed `≥`, and both events sat exactly on a float16 threshold step. A-3 was changed and CONFIRMED, all sessions were re-run, and the match became 33/33.

### 3. Alarm grouping and labels

- Reconcile first: the app's alarm list against the device log, by alarm ID. **The device log wins**; the app contributes labels only. Alarms the app never saw (link loss, storm) are labelled `not seen`.
- Group alarms within the merge window (for example 2 s + the max latency). The group is the unit (R26).
- Attach the operator's label to each group: real / false / unsure / not seen.
- A "missed" mark followed, within the detection window, by a real alarm for the same event is a **late detection**: count it as detected (with its latency), not as a miss plus a false alarm.
- Marks sent after a link loss carry an estimated sample index (from the measured rate). Deduplicate them by `mark_id` before snapping.
- Check that alerts were operator-only during the session (R38). If the subject or site staff were cued, note it: their aftermath is no longer natural.
- Snap staged events and "missed" marks onto the signal (stage 5's snapping rule, current version).

### 4. Exposure

Exposure = recorded detector-on time minus these exclusions, each written down with exact windows in the analysis plan **before** the campaign:

| Exclusion | Window (illustrative) |
|---|---|
| Detector not running | from a `stopped` / `load-failed` event to the next `running` / `reloaded` |
| Storm spans | the logged storm span |
| Stall / overrun settling | the logged span + the max latency |
| Staged events | from the operator's press to the snapped event + the detection window |
| Marks ("missed", "confuser") | the snapped event ± the detection window |
| Pauses | the marked pause |
| Refractory after each alarm group | merge window + max latency (alarms here belong to the same group) |

Split what remains into **unscripted** and **challenge** blocks (R28).

### 5. Rates and bounds (R26)

| Number | How |
|---|---|
| False alarms per 100 h, unscripted | groups labelled false / unscripted exposure, Garwood 95 % CI |
| Same, challenge blocks | reported separately; challenge blocks are designed to provoke alarms |
| Label bounds | lower = false only; upper = false + unsure + not seen |
| Testing groups | always state how many groups the rate comes from |

Only **testing** groups count towards the headline. Tuning groups' field data is reported separately and goes to the tuning store.

### 6. Detection

- Staged events: detected / total, by **type** and by **aftermath** (for example "pump tripped", "inlet reopened", "valve cycled").
- Real events found by marks or by alarms: detected / total, with latency.

### 7. Misses by failing stage

For each miss, replay the emulator with per-stage traces and record **which stage failed**:

```
| Miss | Type | Stage reached | Failed at | Why (signal) |
| m-04 | air lock        | 2/3 | plateau hold | pressure recovered after 1.4 s (self-clearing) |
| m-07 | slow drawdown   | 1/3 | plateau band | current only fell to 85 % of running (soft) |
```

PumpGuard, illustrative: the misses split into two classes.
- **Class R ("recovers"), "self-clearing air lock":** event then recovery. The aftermath gate fails by design.
- **Class W ("weak"), "soft drawdown":** the current change is too small to enter the plateau band.

Class R can only be caught by a front-only program (~90 false alarms per 100 running-hours), so it is **closed** until there are ≥ 12 such events from ≥ 3 sites.

### 8. Hard negatives

Every false alarm on a **tuning** group, with a window of samples around it and its confuser category, goes into `research/field/hard_negatives_<campaign>.csv`. The dashboard-engineer ingests that file into the tuning store (`data/tuning/`, which it owns). Testing-group false alarms never go there (R10). PumpGuard's most useful find (illustrative): a dead-head during a technician's valve test, where pressure falls on the suction side and current sits on a plateau for 9 s. That became a named confuser and a challenge block.

### 9. Field report

`research/field/field_report_<campaign>.md` (template: `FIELD_REPORT.md`):
- the match table;
- rates with CIs and label bounds;
- detection by type and aftermath;
- the misses table;
- hard negatives;
- open issues;
- **"what would change the result"** (feeds stage 11).

## Gate

- Device = emulator on every alarm (or a written, accepted explanation for each exclusion), **or** HALT is in effect.
- Rates are reported with bounds and the number of testing groups.
- Misses are classified.
- Hard negatives are listed in `hard_negatives_<campaign>.csv` and handed to the dashboard-engineer for the tuning store.

## Claude vs human

| Claude (field-analyst) | Human |
|---|---|
| Import, matching, rates, misses, hard negatives, report | Runs field sessions, labels alarms live, marks misses, stages events, varies the aftermath |

## Pitfalls

- **"Probably noise."** An emulator-only alarm was nearly dismissed. It was a semantics bug (`>` vs `≥`) that affected every threshold sitting on a float16 step. L3 exists so this can't be waved away.
- **A confuser test in the wrong block.** A technician ran a valve test during an unscripted block, which inflated the unscripted false-alarm rate. Blocks are marked in the app, and confuser tests belong in challenge blocks.
- **Counting tuning sites in the headline.** Early drafts pooled all sites. Only testing groups count (R10).
- **Phantom alarms.** A session recorded on a trace build showed alarms from programs that weren't loaded. The build read sequencer memory while running (R37). The session was invalid; its data went nowhere.

## Rules

R5, R10, R12, R17, R26, R27, R28, R37, R38.

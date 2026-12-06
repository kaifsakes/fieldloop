# 5. Label & align

**Skill:** `label-align` · **Owner:** dashboard-engineer · **Outputs:** event proposer, a versioned label-snapping rule, confirmed events, comparison views

## Goal

Every event has an exact index in the signal: where it really happened, not where a human pressed a button. Search and validation measure everything relative to these anchors, so an anchor that is off by a second spoils every timeline built on it.

## Inputs

- Imported, QA-checked recordings (stage 4).
- Labels from the app: take labels, marks, alarm labels, with their (imprecise) times.
- The physics note (stage 1): what each event looks like in the signal.

## What to build

### 1. Event schema

For each positive type and each confuser, name the **anchor** and the **sub-events**:

| Event | Anchor | Sub-events | PumpGuard (illustrative) |
|---|---|---|---|
| Fast suction loss | pressure collapse | current drop start, plateau start | Pressure falls by more than 50 % in < 1 s |
| Slow drawdown | plateau start | pressure sag start, current drop start | Current settles onto 40–60 % of running |
| Air lock | pressure collapse | recovery (if any) | Collapse, then a partial or full recovery |
| Normal stop | current to zero | — | — |
| Dead-head | pressure rise | current drop start | — |

Store events as **absolute sample indices** with a status (proposed / confirmed), the rule version, who confirmed them, and when.

### 2. Proposer

Rules that propose each sub-event from the signals the target can see. Keep them simple and explainable. They are a starting point for a human, not the detector.

- The proposer has a **version**. Re-running it never moves a **confirmed** event.
- Proposed events show in the viewer as draggable markers.

### 3. Label snapping (field data)

Human marks in field sessions ("missed dry-run, about 30 s ago", "staged event") are imprecise. Snap each one onto the most likely anchor in the signal with an explicit scoring rule. Illustrative PumpGuard rule v2:

```
candidates = pressure collapses (> 50 % drop within 1 s) in [mark − window, mark + slack]
score      = depth of collapse
           + bonus if a current plateau follows within 3 s
           − penalty × |candidate − expected time|
rules:     a staged event is searched only AFTER the operator's "start" press;
           two labels may never take the same candidate (R12);
           no candidate → label stays "unplaced" and is excluded, with a reason.
```

Record the snapping rule's version on every placed label.

### 4. Confirmation

- A human confirms or drags each proposed anchor, in the viewer.
- **Auto-confirm** is allowed only if the user asks for it, and only after sanity checks (for example: anchor found, inside the take, no gap within 0.5 s, consistent with the take type). Log every auto-confirmation, and give the user a list to spot-check.

### 5. Comparison views

- **Event-aligned overlays:** all events of a type aligned on their anchor, as a median and inter-quartile band per channel, grouped by type, group or confuser.
- **Feature distributions** per class, using only features the target can compute (R2). These feed stage 7.

## Gate

- Every event label in the tuning data is **confirmed**, with a rule version.
- Unplaced labels are listed with reasons.
- Overlays render for every positive type and confuser.

## Claude vs human

| Claude (dashboard-engineer) | Human |
|---|---|
| Writes the proposer and snapping rule, flags doubtful anchors, builds overlays | Confirms or drags anchors, or approves auto-confirm, and spot-checks |

## Pitfalls

- **Anchors on the rebound.** PumpGuard's snapping rule v1 picked the *largest* pressure change near the mark. For 9 of 70 events (illustrative) that was the pressure **rebound** after a valve reopened, not the collapse. Every timeline for those events was shifted by 1–2 s. v2 requires a collapse followed by a plateau, and confirmed events were re-checked.
- **Late button presses.** A technician pressed "staged event" ~20 s after closing the inlet. Without snapping, the event would have been labelled in the middle of the plateau. Rule: search after the "start" press, not around the "done" press.
- **One event, two labels.** Two marks close together both snapped to the same collapse, and the detection counted twice. Rule: no shared anchors (R12).
- **Uncategorised marks.** Four "missed" marks had no category. They counted neither as events nor as exposure, and were lost. The app now forces a category (R13).
- **Re-running the proposer moved confirmed anchors.** An early build did this. Now confirmed events are immutable unless a human moves them.

## Rules

R2, R7, R12, R13.

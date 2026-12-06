---
name: label-align
description: Stage 5 of fieldloop. Puts every label on the real event in the signal. Covers versioned event-proposal rules using target-computable signals, human confirmation, snapping late or early button presses onto the most likely signal event, the no-shared-event rule, and event-aligned comparison views. Use after recordings are imported and whenever labelling rules change.
---

# Stage 5: Label and align

**Owner:** dashboard-engineer.
**Method:** `docs/fieldloop/05-label-align.md`.
**Rules:** R2, R12, R13.

## Steps
1. **Proposal rules.** For each event type, an explicit rule finds the event's anchor points (onset, peak, the start of the aftermath) using only signals in `CONSTRAINTS.md`. Version the rules and store the proposals with that version.
2. **Confirmation.** The user confirms or drags markers in the viewer.
   - Confirmed markers are never moved by a re-run.
   - Auto-confirmation is allowed only on the user's request, after sanity checks (the marker is inside the recording, physically plausible, consistent with the label). Record how many were auto-confirmed.
3. **Snapping field marks.** A documented scoring rule moves a human mark onto the most likely signal event. It weighs:
   - signal strength;
   - expected position relative to the press (staged events: search *after* the press; "missed" marks: search before, using the offset given);
   - a penalty for distance.
   
   Two labels may never share an event. Log rule changes as decisions, and report how many labels moved.
4. **Review a sample by eye.** Show the user 10 random snapped labels, including the hardest. Rule bugs (for example landing on a rebound instead of the event) are common in v1.
5. **Compare view.** Overlays aligned on the anchor (median and IQR by class and group), plus feature distributions, for the pattern-researcher.

## Gate
- Every positive is confirmed on the signal.
- The rule version is recorded in STATUS.
- Uncategorised marks are counted and excluded, with that count reported.

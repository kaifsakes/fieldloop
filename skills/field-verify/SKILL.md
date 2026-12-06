---
name: field-verify
description: Stage 10 of fieldloop. Analyses a field campaign. Covers device-vs-emulator matching alarm by alarm (a halting gate), snapping labels onto signal events, exposure accounting, false alarms per hour by block with bounds, detection by type and aftermath, misses classified by failing stage, hard-negative mining from tuning groups, and the field report. Use after each field session and at the end of each campaign.
---

# Stage 10: Field verify

**Owner:** field-analyst (spawn `fieldloop:field-analyst`). The user runs the sessions and labels the alarms.
**Method:** `docs/fieldloop/10-field-verify.md`.
**Rules:** R12, R26–R30, R37, R38.

## After every session (fast check, same day)
1. Import the device log, app labels and journal. Confirm the detector hash is a known release.
2. **Device vs emulator.** Match alarms within the measured offset window and list the exclusion spans.
   - **Any unexplained mismatch:** write `HALT` in STATUS and STATUS_LOG, and tell the lead. The truth loop (L3) runs before any further session.
3. Look for protocol slips (uncategorised marks, a wrong block type) and tell the user the same day, so the next session avoids them.

## End of campaign
4. Reconcile alarm ids (the device wins; replayed alarms are late; a missed mark plus a later alarm = late detection). Snap labels. Account for exposure:
   - exclude staged and mark windows (exact widths), pauses, detector-off, reload and storm spans, and a refractory period after each alarm group;
   - split into unscripted vs challenge.
5. Compute:
   - false alarms per hour, with bounds and label bounds, for testing groups only (with their count);
   - detection by type, aftermath and group;
   - latency.
6. **Misses by failing stage.** Group them into classes, each with a candidate remedy and the data it would need.
7. **Hard negatives:** list false alarms and misses from **tuning** groups in `research/field/hard_negatives_<campaign>.csv`. The dashboard-engineer adds them to the tuning store. Never testing groups (R10).
8. Write `research/field/field_report_<campaign>.md` (from `docs/templates/FIELD_REPORT.md`) and give the lead a short summary with a recommendation.

## Gate
- Device = emulator on every alarm (or every mismatch explained and fixed, with all sessions re-verified).
- The field report is written.
- Hard negatives are added.

Then the lead runs `iterate`.

---
name: data-protocol
description: Stage 3 of fieldloop. Designs what data to collect, from whom or where, and how much. Covers positives and confusers, staged vs observed events, deliberate variation of the event's aftermath, groups with tuning/testing roles fixed in advance, exposure-hour targets derived from the false-alarm budget, and the field session sheet. Use before the first real recording and before every new campaign.
---

# Stage 3: Data protocol

**Owners:** loop-lead (author) and reviewer.
**Method:** `docs/fieldloop/03-data-protocol.md`.
**Rules:** R10, R13, R24, R26, R28, R30, R38.

## Steps
1. **Event catalogue.** Positive event types, plus the confusers: everyday things the signals could mistake for the event. For each, record whether it can be **staged** safely, or only **observed**.
2. **Aftermath variation (R28).** For each positive, list the ways the period *after* the event can vary, and plan them on purpose. A protocol where every event has a clean aftermath flatters the detector.
3. **Groups and roles (R10).**
   - The holdout unit (subject, site, machine, home, container).
   - Roster in `docs/data/roster.csv`: group, role (`tuning` / `testing` / `holdout`), metadata (never used as a detector input unless decided).
   - Roles are fixed before each group's first recording.
4. **Amounts.**
   - Positives per type per group.
   - Exposure hours of normal operation.
   - **Derive the exposure from the budget.** Showing a rate below λ with zero false alarms needs about 3/λ hours (one-sided 95 %). Reports use the two-sided Garwood interval, which needs about 3.7/λ.
   - State plainly what this campaign can and can't show.
5. **Session design.** Durations, a quiet lead-in and lead-out, a fixed order or randomisation, unscripted vs challenge blocks, staged events at random moments, marks with categories, pauses, operator-only alarms (R38). Write the operator sheet in `docs/data/FIELD_SESSION.md`.
6. **Pilot.** The first session of a campaign is a pilot with pass criteria: device = emulator, the offset window measured, battery lasts, the sheet works. Success criteria go into `research/PREREG.md` after the pilot and before the first campaign group.
7. **Ethics, consent and privacy** as `PROJECT.md` requires. Use anonymous group ids in files. Personal metadata is stored separately, never in file names.
8. Run `design-review`. The user approves.

## Gate
- `docs/data/DATA_PROTOCOL.md` is approved.
- The roster has a role for every planned group.
- The amounts are justified against the budget.

Record it as a decision.

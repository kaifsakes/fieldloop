# STATUS_LOG

> Fictional excerpt. Append only.

- 2026-03-02 10:15: project scaffolded with fieldloop 0.1.0; PROJECT.md approved by the user (D1)
- 2026-03-09 17:40: hardware-researcher: CONSTRAINTS.md + EMULATOR_SPEC.md reviewed, no blocking items; 4 OQs marked BENCH
- 2026-03-18 19:05: firmware-engineer + app-engineer: bench recording B3, device copy = app copy after fill (41,233 ticks, 0 seq gaps); measured tick rate 48.7 Hz (nominal 50)
- 2026-03-20 16:30: CORRECTION: bench B2 was reported as "device = app", but the app had silently dropped the last page. The verify step now compares totals from the close record. Lesson → CLAUDE.md §8
- 2026-04-02 12:00: dashboard-engineer: label-snapping rule v2 (v1 landed 9 of 54 labels on the pressure rebound)
- 2026-04-21 21:10: validator: Run 7, leave-one-site-out 41/54 at 2.9 FA per 100 running-h; in-sample showed 0 FA (screening only)
- 2026-05-09 15:20: validator: holdout S9 opened once on the user's go: B0 4/11, F2 7/11
- 2026-05-10 18:45: emulator-engineer: pg_set_v1 failed read-back on the bench unit before the fleet update (load_state MISMATCH): the 300-byte set crossed the 256-byte bank boundary. Exporter now writes BANK_SEL explicitly (a41c9e2)
- 2026-05-12 11:05: pg_set_v1 on all 9 units, read-back OK (user ran the OTA from the app)
- 2026-05-14 18:40: HALT: field-analyst: 3 emulator-only alarms at site S7 (OQ-5, compare operator). Field sessions stopped (L3)

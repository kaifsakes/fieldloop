# STATUS

> Fictional mid-project snapshot (during field campaign 1).

**Updated:** 2026-05-14 18:40 by field-analyst · history: [STATUS_LOG.md](STATUS_LOG.md)
**Goal (PROJECT.md §1):** dry-run alarm ≤ 10 s, ≤ 0.6 false alarms per 100 running-hours on testing sites, ≥ 80 % of staged dry-runs.

## Now

**2026-05-14 (field rows, by field-analyst)**
- 🔴 **HALT field sessions (L3).** Campaign 1, site S7 day 3: 3 alarms are **emulator-only**. All three have AUX exactly at the P1 collapse threshold (count 1228 = 3.0 bar).
  - Hypothesis: the chip compares `>`, the emulator `≥` (OQ-5 was UNCONFIRMED).
  - Bench test requested from the user: hold AUX at 1228 with the calibrator for 30 s and watch ALERT.
  - Details: `research/field/field_report_campaign1.md` §2.
- Device = emulator on the other 41 alarms (offset −1…+2 ticks) [VERIFIED-HW].
- Resume: `docs/checkpoints/field-analyst.md`.

**2026-05-12 (deploy rows, by emulator-engineer)**
- **`pg_set_v1`** (2 + 1 programs, 300 B, sha8 `3fa91c0e7d22b845`) is on all 9 units. `load_state = VERIFIED` after the BANK_SEL fix (exporter `a41c9e2`, OQ-9 VERIFIED-HW).
- Release manifest approved by the user 2026-05-11.

**2026-05-09 (research rows, by validator)**
- Holdout S9 opened **once**, on the user's go: B0 4/11, F2 7/11, 2 FA each in 31 running-h. F2 → `pg_set_v1`. RUN_LOG Run 9.

## Waiting on the user

1. **Bench test for OQ-5** (above): about 10 min, signal calibrator on the AUX input. It unblocks the field sessions.
2. Approve contract rev 9 (`load_state` in GET_INFO). Both sides are ready; vectors byte-match.

## Roles

| Role | Session (mode B names change; check ListAgents) | Now | Health |
|---|---|---|---|
| loop-lead | lead | Routing the OQ-5 halt; campaign 1 schedule on hold | 🟡 |
| hardware-researcher | (subagent) | Bench procedure for OQ-5 written | ✅ |
| firmware-engineer | fw-2 | Rev 9 `load_state` done (`c07d1f3`), 512 host tests pass | ✅ |
| app-engineer | app-1 | Rev 9 vectors regenerated; app 1.6.0 built, not installed | ✅ |
| dashboard-engineer | dash-1 | Field-session importer v3 (SD + labels sidecar) | ✅ |
| emulator-engineer | (subagent) | Waiting on OQ-5; compare op behind a flag, both variants tested | ⏸ |
| pattern-researcher | (subagent) | Paused until campaign 1 closes | ⏸ |
| validator | (subagent) | Holdout sealed again (used once, Run 9) | ✅ |
| field-analyst | fa-1 | Campaign 1 analysis, HALT raised | 🔴 |
| reviewer | (subagent) | — | — |

## Stages

| # | Stage | State | Evidence |
|---|---|---|---|
| 0 | Spec | ✅ | PROJECT.md rev 2 approved |
| 1 | Hardware research | ✅ | CONSTRAINTS rev 5; OQ-5, OQ-12 reopened by the field |
| 2 | Capture system | ✅ | Bench rec 7: 41,260 samples, phone = SD after gap-fill; OTA A→B→A + rollback |
| 3 | Data protocol | ✅ | DATA_PROTOCOL rev 3; roster committed before the first visit |
| 4 | Dashboard | ✅ | 12 QA checks; measured rate stored per recording |
| 5 | Label & align | ✅ | 48 + 61 events confirmed, snap rule v2 |
| 6 | Emulator | 🟡 | AN examples exact; parity green; **compare op in question** |
| 7 | Pattern search | ✅ (round 1) | Batches 1–4 |
| 8 | Validate | ✅ | leave-one-site-out + holdout once |
| 9 | Deploy | ✅ | `pg_set_v1` on all units |
| 10 | Field verify | 🔴 | HALT (L3) |
| 11 | Iterate | ⬜ | — |

Legend: ✅ done · 🟡 in progress · 🔴 blocked · ⬜ not started · ⏸ paused

## On the devices

| Item | Version | Hash |
|---|---|---|
| Firmware | 1.3.2 | `fw sha8 91d0aa47e3c2b510` |
| Detector set | `pg_set_v1` | `3fa91c0e7d22b845` |
| App | 1.5.4 | APK sha8 `5e0b7c19aa03f4d2` |

## Risks

- Low-demand sites are under-represented (2 of 6 tuning sites). Most leave-one-site-out false alarms come from them.
- OQ-11 (ALERT latency) is still BENCH; the latency claim assumes 1 tick.

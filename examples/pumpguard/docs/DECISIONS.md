# DECISIONS (excerpt)

> Fictional. Owner: loop-lead. Each entry: Decision / Why / What it caught / Limits / Revisit if.

## D1: `docs/PROJECT.md` approved (revision 2)
**Decision.** Detect pump dry-run within 10 s, ≥ 80 % of staged dry-runs on testing sites, ≤ 1 false alarm per pump-week of running. The detector target is the PMX-40 event sequencer. That target choice was recorded separately as D3 (not in this excerpt).
**Why.** The user's spec interview, 2026-03-02. Revision 2 added the exposure unit (running hours) after the reviewer asked "per what?".
**What it caught.** The budget's unit set the data protocol's running-hour target (DATA_PROTOCOL.md §4).
**Limits.** Single-phase pumps of 1–3 kW only.
**Revisit if** three-phase pumps join the fleet.
**Approved by.** the user, 2026-03-02.

## D2: The device's SD copy is the source of truth; the phone copy is a convenience

**Decision.** Every recording is written in full to SD. The app's copy is verified against it, range by range (VERIFY_RANGE), and gaps are filled from it (READ_RANGE).
**Why.** BLE drops frames at reconnects, and phones run out of storage.
**What it caught.** Bench rec 5 "looked complete" on the phone but was missing 212 samples (STATUS_LOG CORRECTION 03-19). Site 3's 90 s gap (phone storage full) was recovered in full.
**Limits.** A failed SD card loses everything since the last sync.
**Revisit if** the backend starts streaming directly from the device.

## D4: Timers in ticks; seconds only for display

**Decision.** Detector timers are designed and stored in ticks. They're converted with the **measured** 48.7 Hz, never the nominal 50 (R3).
**Why.** A 250-tick timer is 5.13 s, not 5.00 s. A 2.7 % error compounds across chained states.
**What it caught.** Run 2's "2 s plateau" stage was really 2.05 s, and that alone changed 2 detections at site S4.
**Limits.** Units vary by ±0.2 Hz. Per-unit calibration isn't modelled.
**Revisit if** the per-unit spread exceeds ±0.5 Hz.

## D6: Group roles by site, fixed before data exists

**Decision.** S1–S6 tuning, S7–S8 testing, S9 sealed holdout. Assigned on 2026-03-14, before any site visit. Testing data never enters the tuning store (R10).
**Why.** Sites differ in pipe run, head and pump model. A detector that "works" on a site it was tuned on says little about the next site.
**What it caught.** Run 4: 0 false alarms in-sample, about 3 per 100 h leave-one-site-out.
**Limits.** 9 sites is still few; S7 and S8 are both high-demand.
**Revisit if** new sites are added: assign roles before their first visit.

## D7: Release `pg_set_v2` with the class W program as a shadow

**Decision.** `pg_set_v2` = `pg_set_v1` plus the per-channel flat fix (OQ-12) and +8 ticks of window slack. The soft-drawdown program runs **log-only** (shadow, R29) on every unit. Released between campaigns (R30).
**Why.** Batches 5–7 converged (+3–6 detections for +2–4 FA per 100 h) whatever the layout (R31). The limit is class W examples, not search.
**What it caught.** —
**Limits.** Shadow hits are unlabelled unless a technician is on site; they give false-alarm candidates, not detections.
**Revisit if** the shadow program logs ≥ 12 soft drawdowns from ≥ 3 sites, or its shadow rate exceeds 5 per 100 running-h.

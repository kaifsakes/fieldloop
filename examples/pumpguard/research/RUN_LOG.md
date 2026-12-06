# RUN_LOG (excerpt)

> Fictional. Owner: validator.
> Every run states its data scope, its mode, how far to trust it, and what it changed. **No run is "final" until a decision record says so.**
> Tuning data: 6 sites (S1–S6), 48 staged dry-runs (8 per site: 3 fast suction loss, 3 slow drawdown, 2 air lock), 131 running-h of normal operation, 61 staged confusers.

## Run 3: 2026-04-24, 6 tuning sites, current-drop sets (A0)

- **Settings:**
  - 2 programs, one per family: pressure-first and current-first;
  - each stage is "I_rms falls below x % of running and stays for t ticks";
  - grid seeded from a depth-3 tree plus feature quantiles (R18);
  - points mode, warm start from Runs 1–2 (R21).
- **Result:**
  - in-sample (screening) 38/48 at 1 FA;
  - **leave-one-site-out 33/48 (69 %) at 2.3 FA per 100 running-h** (3 FA in 131 h; 95 % CI 0.5–6.7).
- **Trust:** the first held-out number. Normal stops and mains sags make up all 3 LOGO false alarms.
- **Next:** the tree's first split is not the drop but what follows it (a flat plateau of current with pressure collapsed). That becomes batch 3.

## Run 4: 2026-04-26, free selection over batch 2 (screening trap)

- **Settings:** free combination search over 1,140 single-program configs from batch 2, ≤ 4 programs, ≤ 512 B.
- **Result:**
  - in-sample **44/48 at 0 FA**;
  - **leave-one-site-out 35/48 (73 %) at 3.1 per 100 h** (4 FA; CI 0.8–7.8).
- **Trust:** **the in-sample number is not a result.** 3 of the 4 LOGO false alarms come from S5 (low-demand cycling), whose fold was tuned without any low-demand site except S2.
- **Changed:** S1 headline rule restated in every summary. The free combination search is retired in favour of base + additions (S4).

## Run 5: 2026-04-28, batch 3, the aftermath plateau → B0

- **Settings:**
  - stage A: pressure collapse (AUX < 3.0 bar, count 1228, f16 `0x64CC`);
  - stage B: wait ≤ 120 ticks for current to settle;
  - stage C: I_rms between 40 % and 60 % of running **and** pressure stays collapsed for 100 ticks (2.05 s at 48.7 Hz);
  - per family; flat-region pick (S3).
- **Result:** **leave-one-site-out 39/48 (81 %) at 3.1 per 100 h** (4 FA; CI 0.8–7.8). +6 vs A0 at +0.8.
- **Pre-registered rule:** keep (≥ +3 at ≤ +1). Named **B0**.
- **Trust:** the plateau window is the only "flat" choice. ±10 % on either edge loses ≤ 1 detection.

## Run 6: 2026-05-02, batch 4, air-lock program → F2

- **Settings:** B0 plus program P3 (PF drops below 0.55 while I_rms ripples; flat windows +20 ticks).
- **Result:** **leave-one-site-out 44/48 (92 %) at 3.9 per 100 h** (5 FA; CI 1.2–8.9). +5 air locks from S1, S3 and S6.
- **Pre-registered rule:** keep.
- **Trust:** the budget (0.6 per 100 h) is **not met** and is not provable on 131 h. Field campaign 1 is evidence-gathering with a technician on site, per the user (D5).

## Run 9: 2026-05-09, holdout S9, opened once

- **Finalists** (pre-registered): B0, F2.
- **Scorer check:** B0 on tuning data = Run 5 exactly.
- **Result on S9** (8 staged dry-runs, 31 running-h):

| Set | Detected | FA | FA per 100 h (95 % CI) |
|---|---|---|---|
| B0 | 4/11 | 2 | 6.5 (0.8–23) |
| F2 | 7/11 | 2 | 6.5 (0.8–23) |

- **Trust:** one site, 8 events; the CI is wide. No retuning after the look (S5).
- **Changed:** F2 → `pg_set_v1` (D5).

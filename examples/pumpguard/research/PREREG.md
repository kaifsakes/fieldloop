# PREREG: decision rules written before each run (R24)

> Fictional. Owner: validator. The pattern-researcher proposes rules; the validator records them **before** the batch is scored. Any later change is logged under "Deviations" with the reason.

## Standing rules (from the user, 2026-04-20)

| ID | Rule |
|---|---|
| S1 | Headline = leave-one-site-out of the **whole selection** (seeding, search, pick). In-sample = "screening" |
| S2 | False alarms per 100 running-h with an exact Poisson 95 % upper bound; merge window 5 s + max latency |
| S3 | A config is eligible only from a **flat region**: ≥ 50 % of its one-step neighbours within 1 detection and +1 FA |
| S4 | An added program must add detections from **≥ 2 sites**; on a tie, fewer programs win |
| S5 | Holdout S9: finalists named here first; scorer checked on the baseline first; opened once, on the user's go; no retuning after |

## Batch 3 (2026-04-27), the aftermath plateau

- **Question:** does a "low flat current + collapsed pressure for > 2 s" stage beat the current-drop stage (set A0, Run 3) at equal false alarms?
- **Keep if:** leave-one-site-out detections ≥ A0 + 3 at LOGO FA ≤ A0 + 1 per 100 h.
- **Name:** if kept, the two family programs with the plateau stage become baseline **B0**.
- **Drop if:** fewer than +3 detections, or more than +1 FA per 100 h.
- **Result:** kept (+6 at +0.8). RUN_LOG Run 5.

## Batch 4 (2026-05-01), air-lock program

- **Keep if:** ≥ 3 of the 12 air locks added, from ≥ 2 sites, at ≤ +1 FA per 100 h.
- **Result:** kept (+5 from 3 sites, +0.8). RUN_LOG Run 6.

## Holdout (2026-05-08)

- **Finalists:** B0 (2 programs) and F2 (B0 + air lock + wider flat windows). No others.
- **Scorer check:** B0 on tuning data reproduces Run 5 exactly. ✅
- **Opened:** 2026-05-09 10:02, on the user's go. B0 4/11, F2 7/11; 2 FA each. **Closed.**

## STOP-2 (2026-05-25), resume conditions for search

- Search is paused (R31).
- **Resume only if:** ≥ 12 soft drawdowns from ≥ 3 sites, **or** ≥ 150 low-demand running-h.

## Deviations

| Date | Rule | Change | Why |
|---|---|---|---|
| 2026-04-29 | S3 | Neighbours = adjacent values of **one numeric setting** only; tie tolerance max(1 detection, 3 %) | The original rule also counted timer-state reorderings as neighbours, so no config was ever "flat". Logged before batch 4 was scored |

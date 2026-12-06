# Field report: campaign 1 (fictional)

> Owner: field-analyst. Set on the devices: **`pg_set_v1`** (sha8 `3fa91c0e7d22b845`), firmware 1.3.2.
> Testing sites only: **S7, S8** (2 sites; every rate below comes from these 2). Dates: 2026-05-12 to 2026-05-21.
> Illustrative numbers.

## 1. Data

| Site | Running-h | Of which challenge blocks | Staged dry-runs | Staged confusers | SD file verified |
|---|---|---|---|---|---|
| S7 | 118 | 14 | 7 | 18 | ✅ CRC clean |
| S8 | 94 | 12 | 7 | 15 | ✅ CRC clean, 1 gap refilled |
| **Total** | **212** | **26** | **14** | **33** | |

**Exposure** excludes staged-event windows (−10 s … +60 s), marks and pauses.

## 2. Device vs emulator (gate, R27)

| Check | Result |
|---|---|
| Device alarms (from SD) | 41 |
| Emulator alarms, compare `≥` (old assumption) | 44: **3 emulator-only**, all with AUX exactly at count 1228 → **HALT 05-14** |
| Bench test (the user, 05-15) | AUX held at 1228 for 30 s, no ALERT. The chip uses `>`. OQ-5 → VERIFIED-HW |
| Emulator alarms, compare `>` | 41: **41/41 matched**, offset −1…+2 ticks |
| Re-verification of all earlier sessions with `>` | Bench recs 1–7, holdout S9, tuning sites: no score changed by more than 1 event |
| Combined-channel flat stage | Passed 0 times on the chip vs 6 in the emulator. Per-channel reset semantics (OQ-12). Fix goes into `pg_set_v2`, not mid-campaign (R30) |
| Tail start latency | Chip 2–4 ticks later than the emulator; matched with a ±5-tick window. Fix: +8 ticks of slack in v2 |

## 3. False alarms (R26)

**Unit:** an alarm group (alarms within 5 s + max latency count as one).

| Block | Running-h | False groups | Unsure | FA per 100 running-h | 95 % CI (Garwood) | Upper bound incl. unsure |
|---|---|---|---|---|---|---|
| Unscripted | 186 | 3 | 1 | 1.6 | 0.3–4.7 | 2.2 |
| Challenge | 26 | 1 | 0 | 3.8 | 0.1–21 | 3.8 |
| **All** | **212** | **4** | **1** | **1.9** | **0.5–4.8** | **2.4** |

Budget: 0.6 per 100 running-h. **Not met**, and not excluded either. Proving 0.6 at 95 % would need about 620 running-h with zero false alarms.

**False alarm causes:**
- dead-head with a leaking check valve (×2: S7 unscripted and challenge);
- low-demand cycling at S8 (×2).

## 4. Detection (staged dry-runs)

| By type | Detected |
|---|---|
| Fast suction loss | 6/6 |
| Slow drawdown | 2/4 |
| Air lock | 2/4 |
| **Total** | **10/14 (71 %)** |

| By aftermath (R28) | Detected |
|---|---|
| Pump left running | 6/7 |
| Technician stopped the pump at 5–8 s | 1/3 |
| Inlet partly reopened | 3/4 |

**Median latency:** 6.2 s from the confirmed collapse (max 9.4 s).

## 5. Misses by failing stage

| Class | Count | Failing stage | What happened |
|---|---|---|---|
| **A: self-clearing air lock** | 2 | Plateau hold (stage C) | The pump re-primed within 3 s, so the plateau never held 100 ticks. Arguably not a dry-run worth alarming on; the user to decide (open in DECISIONS) |
| **B: soft drawdown** | 2 | Collapse (stage A) | Pressure hovered at 3.2–3.6 bar, never below 3.0. Same class as RESEARCH_LOG Idea 5 |

## 6. Hard negatives

**Testing data stays testing (R10).** These events are **not** added to the tuning store. They tell us which confusers to stage at the *tuning* sites next campaign:
1. dead-head with a leaking check valve: stage at S1–S6 (≤ 60 s, user rule 03-11);
2. low-demand cycling: add low-demand tuning sites (4 planned).

## 7. Invalid data

Bench rec 11 (debug build 1.3.2-T, which traced sequencer state over SPI) had **14 alarms from programs 4–8, which weren't loaded**. That's the chip's memory being corrupted by the reads (OQ-10, R37). It's excluded from everything.

## 8. Recommendation to the lead

Go to `iterate`:
- release `pg_set_v2` between campaigns with the per-channel flat stage and +8 ticks of slack;
- decide on class R;
- collect low-demand hours.

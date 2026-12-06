# CONSTRAINTS: what the PMX-40 sequencer can compute (excerpt)

> Fictional part. Owner: hardware-researcher. Every row cites a page or a bench result.
> **Never propose a detector stage this file doesn't allow (R1, R2).**

## 1. Inputs (the only signals a program can test)

| Signal | Meaning | Units the sequencer uses | Raw format | Source |
|---|---|---|---|---|
| `IRMS` | RMS current, one metering window | A | float16 | DS p. 31 [DOC] |
| `PACT` | Active power | W | float16 | DS p. 31 [DOC] |
| `PF` | Power factor, 0–1 | — | float16 | DS p. 32 [DOC] |
| `AUX` | AUX ADC, after the gain set in `AUX_CFG` | **counts**, not bar | float16 of a 12-bit count | DS p. 34 [DOC] |

- **Pressure:** `AUX` counts = `bar × 409.5` with the transducer and gain we use (0–10 bar → 0–4095). Every pressure threshold is written in bar **and** in counts **and** in float16 hex.
- **Gain is part of the frozen config (R4).** Changing `AUX_CFG` invalidates every pressure threshold.

## 2. Time base

| Item | Value | Evidence |
|---|---|---|
| Nominal update rate | 50 Hz | DS p. 12 [DOC] |
| **Measured update rate** | **48.7 Hz** (±0.2 over 9 units) | Bench count vs MCU RTC over 1 h [VERIFIED-HW] |
| One tick | One metering update (20.5 ms measured) | — |
| Timers | 8-bit, **≤ 255 ticks** (5.2 s at 48.7 Hz) | AN p. 9 [DOC] |
| Long waits | Chain two timer states; there is no 16-bit timer | AN p. 11 [DOC] |
| Tail-start latency | A timer state entered from another program's exit starts **2–4 ticks late** | Field campaign 1 [VERIFIED-HW] |

**Rule:** timers are designed in ticks and converted with 48.7 Hz, never 50 (R3).

## 3. Thresholds

- float16 (IEEE binary16). Each threshold is stored as 2 bytes; compare the quantised value, not the decimal.
- **Comparison is strict `>` for "above" and `<` for "below".**
  - [VERIFIED-HW] in field campaign 1.
  - The emulator's earlier `≥` assumption was wrong (OQ-5).

## 4. Resources per program and per set

| Resource | Limit | Source |
|---|---|---|
| Programs | 8 | DS p. 40 |
| States per program | 6 | AN p. 7 |
| Thresholds per program | 3 | AN p. 7 |
| Timers per program | 2 | AN p. 7 |
| Conditions per state | One RESET and one NEXT | AN p. 8 |
| Program memory | 512 B total, **two 256 B banks; writes do NOT auto-increment across the bank boundary; write `BANK_SEL` explicitly at 0x100** | DS p. 41 + bench [VERIFIED-HW] |

## 5. Not computable on the sequencer (forbidden as detector features)

- arithmetic between channels (I/P ratios, differences);
- averages, variance, RMS of RMS, derivatives or slopes;
- any filtering beyond the chip's fixed metering window;
- "same condition on two channels" as one stage: the chip resets on *either* channel. Build two per-channel resets instead [VERIFIED-HW];
- anything spanning more than 255 ticks without chaining timer states.

These may be used **in the dashboard** to understand the data, never as detector stages.

## 6. Safe and unsafe operations while the sequencer runs (R37)

| Operation | Safe? |
|---|---|
| Read `SEQ_STATUS`, `SEQ_MASK` | Yes |
| Read or write program memory | **No.** Phantom alarms on a debug build. Disable the sequencer first |

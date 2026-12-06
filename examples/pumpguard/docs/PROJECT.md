# PROJECT: PumpGuard

> Fictional example. All parts and numbers are illustrative.

**Status:** APPROVED by the user, rev 2.
- rev 1 → rev 2: false-alarm budget changed from per day to per pump-week of running.

## 1. The pattern

| | |
|---|---|
| **Detect** | **Dry-run**: the pump keeps running after its water supply is gone (fast suction loss, slow drawdown, air lock) |
| **Never call it dry-run** | Dead-head (discharge valve closed), normal stop, mains sag or brown-out, low-demand cycling, priming at start-up (first 20 s) |
| **Latency** | Alarm ≤ 10 s after the pressure collapses |
| **False-alarm budget** | ≤ 1 per pump-week of running (168 running-h), about **0.6 per 100 running-hours**, measured on testing sites with a 95 % upper bound |
| **Detection target** | ≥ 80 % of staged dry-runs on testing sites, by type |
| **Why it matters** | Seal and impeller damage within 3–10 min of dry-running; the site may be remote |

## 2. The system

| Part | What | Notes |
|---|---|---|
| Sensor / front end | **PMX-40** power-monitor IC (fictional): I_rms, P_active, PF, AUX ADC → 0–10 bar pressure transducer on the discharge line | Metering update 50 Hz nominal |
| Target detector | PMX-40 **event sequencer**: 8 programs, ≤ 6 states each, 3 thresholds + 2 timers per program, float16 thresholds, 512 B program memory (two 256 B banks) | Raises the ALERT pin; status register gives the program mask |
| Controller | ESP32-class MCU, dual-core, 4 MB flash | A/B OTA partitions |
| Storage | microSD, self-describing binary log | Device copy is the source of truth |
| Link | BLE to the technician app; Wi-Fi to the backend for OTA | BLE MTU 185 |
| Collection platform | Android technician app | Forced-category marks, alarm labels |
| Analysis | PC dashboard (Python) | Offline |

## 3. Groups and roles (R10)

| Unit | Count | Roles |
|---|---|---|
| **Site** (one pump installation) | 9 | Tuning: S1–S6 · Testing: S7–S8 · **Sealed holdout:** S9 (validator only) |

## 4. Human gates (R32)

| Action | Who |
|---|---|
| Staging events at a site, labelling | The user's technicians |
| Flashing over SWD/UART | The user only (blocked by the flash-gate hook) |
| OTA to field units | The user, from the app, after the release manifest is approved |
| Opening the holdout | The user says "go"; the validator runs it once |
| Approving designs and releases | The user |

## 5. Standing user rules

- 2026-03-04: no firmware change goes to a field unit except as a release bundle through the app.
- 2026-03-11: technicians never stage a dead-head for more than 60 s (pump safety).
- 2026-04-02: debug builds are never installed on field units.

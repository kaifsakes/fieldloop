# Glass-break: fieldloop with a small neural network (fictional)

> Everything here is invented: the parts, the homes, every number. It shows **how the loop adapts when the detector is a small int8 model** instead of thresholds and timers.

## The project

| | |
|---|---|
| **Pattern** | A window or glass door breaking, in a home, for an alarm panel |
| **Never call it glass-break** | Dropped plates or glasses, keys on a tiled floor, a dog bark, TV and music (including film glass-breaks), cutlery in a sink, a door slam |
| **Latency** | ≤ 1 s |
| **Budget** | ≤ 1 false alarm per home-**month** (about 0.033 per home-day) |
| **Sensor** | MEMS microphone, PDM, 16 kHz, fixed gain (frozen, R4) |
| **Target** | Fictional **GB-M4**: Cortex-M class MCU, 64 KB RAM, no FPU used in the detector path. A 4-layer **int8 CNN** on 40-band log-mel frames (25 ms window, 10 ms hop), computed in fixed point |
| **Groups** | **Homes** (room acoustics dominate). 10 tuning, 3 testing, 2 sealed holdout |
| **Collection** | The same panel hardware in "capture mode" plus a phone app over BLE. The app marks events with forced categories (R13). The device keeps a rolling 10 s buffer and saves a clip around each mark and each alarm, plus **continuous ambient hours** (log-mel only, not raw audio, for privacy) |

## What changes, stage by stage

### 1. Hardware research: the "constraint rulebook" is about arithmetic

The hardware-researcher's `CONSTRAINTS.md` lists what the deployed model can compute:
- int8 weights and activations;
- int32 accumulators;
- the exact requantisation formula (multiplier + shift, round-half-away-from-zero);
- which ops the device kernels support (conv2d, depthwise conv, average pool, fully connected, ReLU; **no** LSTM, no softmax on device, so the score is compared raw);
- the RAM budget for activations (24 KB);
- the fixed-point log-mel front end: its exact table lookups and Q-formats.

**R2 here means:** a model that only works in float32 on the PC is not a candidate.

**Open questions:**
- **OQ-3:** does the vendor kernel round or truncate on requantisation? **ANSWERED [DOC]**: round-half-away-from-zero, kernel source line cited.
- **OQ-6:** is the log-mel front end in the vendor library bit-identical between versions 2.1 and 2.3? **BENCH**: it wasn't. 2.3 changed one table, so the firmware pins 2.1 (decision D3).

### 2. Capture: privacy shapes the contract

- Raw audio is only saved in 3 s clips around a mark or an alarm, with the homeowner's consent setting on.
- Ambient hours are stored as **log-mel frames computed on the device**: the same int16 values the model sees, not a re-computation on the PC.
- That makes the **log the detector's view** (the same idea as reading the sensor's own filtered register).

**L4 fired** when the app team asked for the front-end library version in every clip header. Two homes had been recorded on 2.3 before the pin.

### 3. Data protocol: confusers are recorded on purpose

- **Staged positives,** per tuning home: 6 panes broken in a frame rig (the user's technicians, with eye protection).
- **Staged confusers:** 10 drops of crockery, 10 key drops, a 20 min TV block with film glass-breaks.
- **Unscripted:** 7 days of ambient per home.
- **The aftermath is varied (R28):** sometimes the rig is left quiet, sometimes someone sweeps up, sometimes the TV keeps playing.

### 4–5. Dashboard and labels

- **Snapping the label to the signal (R12):** a press can be 1–4 s late. The label snaps to the **onset of the broadband shatter tail**: the first frame where energy above 4 kHz rises 12 dB over the previous 500 ms and stays up for ≥ 60 ms.
- **Snap rule v1** used the loudest frame instead. On 7 of 60 events that was the thud of the frame rig, not the glass. v2 fixed it.
- **Gaps:** dropped BLE packets in ambient hours are gaps (R7). A gap within 1 s of a mark fails the clip, until it's recovered from the device's SD copy.

### 6. Emulator: bit-exact int8 reference

- The **emulator** is a Python/C reference of the exact int8 kernels and the fixed-point front end. Given the same input frames and weights, it must produce the **same int8 output bytes** as the device. It is not "close in float".
- **Parity test (R15):** the emulator vs the device's C compiled for the host, on 5,000 random inputs and on every recorded clip. 0 differing output bytes.
- **The training-time model** (float, PyTorch with fake-quant) is the *surrogate*. It's used for training only. **Every score in the run log comes from the int8 emulator,** not from the float model.

**What it caught.** The float model scored 96 % on validation; the int8 emulator, 89 %. The gap was the front end: the PC training pipeline computed log-mel in float, but the device uses a 256-entry log table. Training was moved onto the device-exact front end.

### 7. Pattern search: architecture + threshold + gating

The pattern-researcher's "configs" are:
- model widths and depths that fit 24 KB of activations;
- the score threshold;
- a **two-stage gate**. A cheap stage checks for a low-frequency thud (energy below 500 Hz rises ≥ 15 dB), and the CNN only runs for 300 ms after it. This mirrors the physics of breaking glass: **a thud, then a broadband shatter tail within 150 ms**.

The rules still apply:
- seeds come from the data (R18);
- flat region (R19): pick a threshold where ±2 score steps change ≤ 1 detection;
- leave-one-home-out of the **whole training + selection** (R23).

**In-sample vs held out.** In-sample, 0 false alarms in 70 home-days. Leave-one-home-out: **0.11 per home-day** (8 in 70 home-days; 95 % CI 0.05–0.23). Almost all of it came from two homes with tiled kitchens.

### 8. Validate

- **Finalists:** M2 (no gate) and M2G (with thud gate). Named in `PREREG.md`.
- **Holdout homes opened once:**
  - M2: 11/12 detected, 3 false alarms in 14 home-days;
  - M2G: 11/12 detected, 1 false alarm.
- M2G goes forward.

### 9. Deploy: OTA of a model blob

- **Export gate (R16):** the int8 C on the device equals the reference on every clip (0 differing bytes). Weights hash, front-end version and threshold all go in the manifest.
- The model is a separate **blob** in its own flash slot, so a model update doesn't need a firmware release. The device checks the hash and the front-end version before activating it, and keeps the previous blob for rollback.

### 10. Field verify

- **Device vs emulator:** the panel logs the int8 score of every gated window. The emulator replays the saved clips and must reproduce every score byte (R27). One mismatch in the first week came from a firmware build with a different compiler optimisation level, which changed a saturating add. HALT, fixed, re-verified.
- **False alarms per home-day, with Poisson bounds (R26),** split into unscripted vs TV-challenge blocks.

### 11. Iterate

- Hard negatives (tiled-floor key drops) from tuning homes go into training.
- Search converged: three architectures all at +1 detection for +0.03 FA per home-day. Stop (R31). The limit is **homes with hard floors**; recruit 5 more.
- The next model ships as a **shadow** first (R29): it logs scores, never alarms, and is compared with the live model on the same events.

## Same loop, different target: the mapping

| Loop idea | Threshold/timer target (PumpGuard) | int8 model target (here) |
|---|---|---|
| Constraint rulebook | Signals, float16, timers, resources | Ops, int8/int32, requantisation, RAM, front-end tables |
| Bit-exact emulator | Runs the sequencer bytes | Runs the int8 kernels + fixed-point front end |
| Fast surrogate | Vectorised chain evaluator | Float model with fake-quant (training only) |
| Search space | Thresholds, timers, stages | Architecture, threshold, gating stage |
| Export gate | `decode(encode)`, emulator = surrogate | Device C output = reference, every clip |
| OTA | Detector set blob / firmware | Model blob in its own slot |

# Cold-chain: fieldloop on slow signals with a cloud-side detector (fictional)

> Everything here is invented: the parts, the containers, every number. It shows **how the loop adapts when signals are slow (minutes to days), the link is lossy, and the detector runs in the cloud**.

## The project

| | |
|---|---|
| **Pattern** | **Door-seal failure** on refrigerated shipping containers ("reefers"): a worn or torn gasket lets warm, humid air in. Cargo spoils slowly, and the compressor wears out |
| **Never call it seal failure** | Defrost cycles, hot loading (warm cargo just loaded), door-open events during inspection, setpoint changes, ambient heat waves |
| **Latency** | Within 24 h of the seal failing |
| **Budget** | ≤ 1 false alarm per container-**quarter** (about 0.011 per container-day) |
| **Sensors** | Supply-air and return-air temperature (PT1000), door contact, compressor current (CT clamp) |
| **Device** | Fictional **RC-LoRa** node: low-power MCU. Every **2 minutes** it computes min/max/mean per channel in **fixed point (Q8.8 °C, Q4.12 A)** and uplinks over LoRaWAN (≈ 30-byte payload) |
| **Detector** | **Cloud rule engine**: rules over the aggregate stream. Rule thresholds are a **config blob** downlinked to the nodes (so nodes can flag locally when out of coverage) and loaded in the cloud |
| **Groups** | **Containers** (each unit's refrigeration and insulation differ). 40 tuning, 12 testing, 8 sealed holdout |
| **Labels** | A technician app used at depots: inspect the gasket and log `seal_ok / seal_worn / seal_torn` (forced category, R13), plus defrost and loading events from the reefer controller's own log |

## What changes, stage by stage

### 1. Hardware research: the "target" is the aggregation

- The detector runs in the cloud, so it has lots of compute. **But it only ever sees the device's 2-minute aggregates.**
- The hardware-researcher's `CONSTRAINTS.md` therefore describes:
  - the **node's fixed-point aggregation**: Q-formats, saturation, how `mean` is computed (sum of 120 one-second samples in an int32, then shift);
  - the payload encoding;
  - what is lost: no sub-2-minute events, no spectra.
- **R2 here means:** no rule may use a signal finer than 2 minutes or a quantity the payload doesn't carry. A beautiful 1 Hz feature from a lab logger is not a candidate.
- **R3, the measured clock:** node clocks drift up to 40 s a day, so the cloud timestamps by the node's frame counter plus the network-server receive time, both stored.

### 2. Capture: the lossy link shapes everything

- LoRaWAN loses 3–15 % of uplinks in port yards.
- **Lost packets are gaps, never interpolated (R7).**
- The node keeps 14 days of aggregates in flash, and the depot app can pull them over BLE to fill gaps (the device copy is the source of truth).
- **Contract (L4):** rev 5 added a **frame counter** to every payload after a gateway duplicated uplinks and the cloud double-counted compressor duty.

### 3. Data protocol

- **Positives:**
  - containers whose gasket a technician found worn or torn at a depot inspection;
  - plus 6 "staged" units with a gasket section deliberately removed in a test yard (with cargo-free loads).
- **Confusers** come from the reefer controller's own event log: defrost, setpoint change, door open.
- **The aftermath is varied (R28):** some staged units are re-sealed after 2 days, and some sit through a heat wave.

### 4–5. Dashboard and labels

- **Snapping the label to the signal (R12):** an inspection finding says "torn on 14 March" but the tear happened earlier. The dashboard snaps the label onto the **onset in the signal**, under a versioned rule: the first day where compressor duty rises ≥ 8 points above the container's own 14-day median and stays up for 3 days.
- **Rule v1** snapped to the day the duty rose fastest. On 5 of 31 units that was a heat-wave day. v2 requires the rise to persist after ambient falls back.
- **QA (R8):**
  - uplink loss per day;
  - frame-counter resets;
  - a stuck PT1000 (a flat reading for 6 h);
  - door contact chattering.

### 6. Emulator: parity between the node and the cloud

- There's no sequencer to emulate. The bit-exact part is the **aggregation**.
- The emulator recomputes the node's fixed-point min/max/mean from a 1 Hz bench log and must match the uplinked bytes exactly (R14).
- **What it caught.** The cloud originally recomputed "duty" from mean current in float, and disagreed with the node's on-device duty counter at the Q4.12 rounding edges. The cloud now uses the node's integer counter, not its own float version.
- The **rule engine** itself has two implementations, because the node runs the downlinked config locally when out of coverage:
  - the cloud's (SQL);
  - the node's (C).
  
  A parity test runs both on every recorded container stream (R15).

### 7. Pattern search

**The obvious feature failed.** "Return air is too warm" doesn't separate: hot loading and defrost both do it.

**The aftermath does:**
1. after each door-close, the **return-air temperature shows a sawtooth** (a fast recovery, then a slow creep back up) that a good seal doesn't have;
2. over days, **compressor duty creeps up** relative to the same container's own history.

Two families got one rule each:
- **acute (torn):** the sawtooth after door-closes;
- **chronic (worn):** the duty creep.

Run with the usual discipline:
- seeded grids (R18);
- flat region (R19);
- round thresholds (R20): "+8 duty points", not "+7.63";
- **leave-one-container-out of the whole selection (R23)**.

**In-sample vs held out.** In-sample: 0 false alarms in 1,900 container-days. Leave-one-container-out: **0.016 per container-day**, mostly from containers carrying fruit that keeps respiring (warm) for days after loading.

### 8. Validate

- **Finalists** named first: R-acute alone; R-acute + R-chronic.
- **Holdout** (8 containers, 600 container-days) opened once, on the user's go:
  - R-acute: 3/5 seal faults, 2 false alarms;
  - R-acute + R-chronic: 5/5, 3 false alarms.
- The user chose the combined set, accepting the false-alarm cost, because a missed chronic leak spoils a whole cargo.

### 9. Deploy: config-blob OTA

- **Export gate (R16):** the SQL and C rule implementations give identical alarms on every recorded stream. The blob carries its hash.
- The node accepts a blob only if the hash matches and the aggregation format version is the one it runs. It keeps the previous blob.
- **Shadow first (R29):** the new rules run in log-only mode across the whole fleet for 4 weeks next to the old rules. Then the rollout is staged.

### 10. Field verify

- **Node vs cloud:** every node-side local alarm (raised while out of coverage) must match a cloud alarm once the backlog uploads (R27). One mismatch was a node that had missed a downlink and was still running the old blob. That's why the blob hash is now in every uplink (R17).
- **False alarms per container-day with Poisson bounds (R26),** split by cargo type.
- **Misses by failing rule:**
  - one chronic leak in a container that was rarely opened, so it had no door-close sawtooth and its duty creep was masked by winter;
  - this is class W ("the signal isn't there"), not a threshold problem.

### 11. Iterate

- Fruit-respiration loads (from tuning containers) go into the tuning store as hard negatives. A rule refinement excludes the first 72 h after loading. It is pre-registered (R24) and wins under leave-one-container-out.
- **Stop (R31):** further rule shapes all trade 1 detection for +0.004 FA per container-day. The limit is **winter data**: request a winter campaign.

## Same loop, different time scale: the mapping

| Loop idea | PumpGuard (ticks at 48.7 Hz) | Cold-chain (2-minute aggregates) |
|---|---|---|
| Measured clock | Sample counting vs RTC | Frame counter + receive time; drift per node |
| Gaps | BLE drop, refilled from SD | Lost uplinks, refilled from node flash over BLE at depots |
| Bit-exact part | Sequencer program bytes | Fixed-point aggregation + two rule-engine implementations |
| Group for held-out validation | Site | Container |
| Exposure unit | Running-hour | Container-day |
| OTA | Detector set blob | Rule config blob |

# Examples

These examples are **fictional**. The parts (PMX-40, GB-M4, RC-LoRa node), the sites, the people and every number are invented for illustration. The patterns of success and failure are real: each one shows a way a sensor research loop goes right or wrong, and the rule that came out of it.

| Example | Domain | Target detector | What it shows best |
|---|---|---|---|
| [`pumpguard/`](pumpguard/) | Dry-run detection on small water pumps (current + pressure) | Threshold/timer **event sequencer inside a power-monitor IC** | **The full loop, stages 0 to 11, plus one iterate turn**, with the project documents as they would really look. Hardware rulebook first (R1/R2), measured clock (R3), bit-exact emulator (R14), label snapping (R12), leave-one-site-out vs in-sample (R23), one-time holdout (R25), device-vs-emulator halt (R27), knowing when to stop (R31) |
| [`glassbreak/`](glassbreak/) | Glass-break detection in homes (audio) | **int8 CNN** on a Cortex-M class MCU | How the loop adapts when the detector is a small neural network: the emulator is bit-exact int8 reference kernels, search covers architecture, threshold and gating, and the export gate checks int8 C output against the reference on every clip |
| [`coldchain/`](coldchain/) | Door-seal failure in refrigerated containers (temperature, door, compressor current) | **Cloud rule engine** fed by fixed-point aggregates over LoRaWAN | Slow signals (minutes, days); the "emulator" is parity between device aggregation and cloud; lost packets are gaps (R7); config-blob OTA; shadow rules across a fleet (R29) |

## How to read them

- Start with [`pumpguard/README.md`](pumpguard/README.md). It's a project diary that names, at each stage:
  - which agent role or the human did the work;
  - which gate passed, and on what evidence;
  - which feedback loop (L1–L6 in [`../AGENTS.md`](../AGENTS.md)) fired.
- Then open the PumpGuard documents it links to. They are filled-in versions of the files in [`../templates/`](../templates/).
- The glass-break and cold-chain walkthroughs are shorter. They focus on what changes when the target or the time scale changes, and what stays the same.

All numbers are illustrative. Don't cite them as results.

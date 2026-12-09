# 6. Emulator

**Skill:** `emulator` · **Owner:** emulator-engineer · **Outputs:** `emulator/`: encoder/decoder, bit-exact emulator, fast surrogate, parity test, `ASSUMPTIONS` list, export gate

## Goal

A PC program that runs **the exact artifact the device will run** on recorded data and gives the same alarms at the same sample indices. Every score in stages 7–10 comes from it. If it is wrong, every number is wrong; if it is right, the device should agree with it alarm for alarm (R27).

## Inputs

- `docs/hardware/EMULATOR_SPEC.md` and the vendor examples (stage 1).
- `CONSTRAINTS.md`: number formats, time base, resources.
- Recorded raw samples (stage 4).

## What to build

### 1. Encoder and decoder

`encode(program) → bytes` and `decode(bytes) → program`, for whatever the artifact is:

| Target | Artifact | Encoder |
|---|---|---|
| On-chip sequencer or state machine | Program bytes, register writes | Assembler from a readable program text |
| MCU fixed-point C | Parameters header, or compiled code | Parameter packer; the C itself is shared |
| DSP block | Coefficient registers | Quantiser + register map |
| int8 model | Weights, scales, zero points | Converter + quantisation report |
| Cloud rules | Rule config (JSON/YAML) | Schema-validated writer |

- Round trip: `decode(encode(p)) == p`, and `encode(decode(b)) == b`.
- The encoder reproduces every vendor example **byte for byte**.

### 2. Bit-exact emulator

Input: the **bytes** (not the idea) and the raw recorded samples. Output: alarms `(sample index, program mask, outputs)`.

- Convert inputs exactly as the target does (float16 rounding, fixed-point saturation, int8 scaling).
- Implement the state semantics from the spec: tick ordering, resets, timer start, timer overflow, outputs.
- Start from reset at each **detector enable** index in the recording, as the device does.
- Every behaviour the documents don't settle goes into an **`ASSUMPTIONS` list**, each one marked UNCONFIRMED (R5):

```
A-3  Comparison is ≥ (spec silent)                      UNCONFIRMED → field match 2025-… → CHANGED to >, CONFIRMED
A-5  Timer starts on the tick after state entry          UNCONFIRMED
A-7  Writes past 0x0FF do not carry into the next bank   CONFIRMED (bench, HARDWARE_CHECKS #12)
```

The emulator prints this list with every run report and every export.

Side examples:
- Glass-break: compile the same fixed-point front-end C and the reference int8 kernels for the PC, and check the rounding and requantisation against the device's kernel library on recorded clips.
- Cold-chain: run the production rule engine itself on recorded uplinks. "Bit-exact" here means the same code and the same timestamps.

### 3. Fast surrogate

The search ([07](07-pattern-search.md)) evaluates thousands of configurations on hours of data, and the byte-level interpreter may be too slow. Write a **vectorised evaluator** for the common program shapes, working on precomputed target-format inputs.

Write it in Python first (NumPy, Numba for loops that carry state). Once the emulator and the surrogate run on the real tuning store, run the **Python-or-Rust check** in [14-python-or-rust](14-python-or-rust.md). Move a kernel to Rust only if it passes, and record the result as a decision either way.

### 4. Parity test (R15)

- Generate random programs or configurations within the resource limits, and random or recorded inputs.
- Assert that the surrogate's alarms equal the bit-exact emulator's alarms, index for index.
- Run it in CI and before every search batch.
- Shapes the surrogate doesn't support go through the slow path. Never approximate them.

### 5. Resource checker

Bytes, programs, states, thresholds, timers, banks or pages, memory, latency bound. A set that doesn't fit is rejected before scoring.

### 6. Export gate (R16)

`export(set)` writes nothing unless:
1. the round trip is identical;
2. the bit-exact emulator equals the surrogate on **every** tuning recording;
3. the resources fit;
4. the register sequence handles **every bank or page boundary explicitly**.

Output: every format the device and its integrators need (for example a C header, a binary blob, a JSON with a register-write table, a vendor script format), each carrying the set name, version, **SHA-256**, the max latency and the `ASSUMPTIONS` list.

## Testing

| Test | What it proves |
|---|---|
| Vendor examples | Encoder and semantics match the documents |
| Round trip | No information lost |
| Parity (randomised) | The surrogate equals the emulator |
| Register sequence | Bank/page boundaries handled; read-back sequence correct |
| Golden recordings | Known alarm indices on fixed recordings do not change between versions |

## Gate

- Vendor examples reproduced byte-exact.
- The parity test passes on at least 1,000 random cases.
- The `ASSUMPTIONS` list is written.
- The export gate refuses a deliberately broken set.

## Claude vs human

| Claude (emulator-engineer) | Human |
|---|---|
| Writes encoder, emulator, surrogate, tests, gate; keeps `ASSUMPTIONS` honest | Runs bench checks that confirm assumptions; reviews the export formats |

## Pitfalls

- **Re-implementing the idea instead of the artifact.** An early PumpGuard prototype simulated "current below X for Y seconds" in floating point. It disagreed with the chip by up to 2 ticks and on thresholds near float16 steps. The emulator must run the bytes.
- **The bank boundary.** A 300-byte program set (illustrative) crossed the 256-byte bank boundary. The register sequence assumed writes would carry into bank 1; they wrapped inside bank 0. The device refused detector mode on read-back, which is exactly what read-back is for. Fix: an explicit bank select at the boundary in the export, plus a register-sequence test.
- **Combined-channel conditions.** A "both current and pressure flat" condition in one state behaved differently on the chip than in the emulator. The spec was ambiguous about how a multi-channel mask is evaluated. Until the chip confirms the semantics, programs use per-channel reset conditions that read the same either way (R5).
- **Timer start latency.** The chip started tail timers 2–4 ticks late relative to the emulator. Single-shot windows with 1 tick of slack failed on the device. Fix: model the latency as a range, and give windows +8 ticks of slack (illustrative).

## Rules

R5, R14, R15, R16, R17, R2, R11.

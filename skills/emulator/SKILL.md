---
name: emulator
description: Stage 6 of fieldloop. Builds a bit-exact emulator of the detector target, whatever it is (sensor-side state machine, fixed-point MCU code, DSP block, int8 model, cloud rule engine). Covers encoder and decoder, vendor test vectors, an ASSUMPTIONS list, a fast surrogate with a randomised parity test, and the export gate. Use before any search, and when the device and emulator disagree.
---

# Stage 6: Emulator

**Owner:** emulator-engineer (spawn `fieldloop:emulator-engineer`).
**Method:** `docs/fieldloop/06-emulator.md`.
**Rules:** R5, R14, R15, R16, R17.

## Steps
1. Read `docs/hardware/EMULATOR_SPEC.md` and `CONSTRAINTS.md`.
2. **Encoder and decoder** for the artifact (program bytes, register writes, config blob, model weights). Round-trip tests.
3. **Emulator** that executes the encoded artifact sample by sample, with exact number formats, rounding, saturation, comparisons, resets, timers and paging.
4. **Vendor vectors.** Reproduce every worked example byte for byte. Until they pass, nothing else counts.
5. **`ASSUMPTIONS`:** `A-<n>` entries, each UNCONFIRMED / CONFIRMED / CHANGED with evidence. Expose them in the code (a constant list) so reports can print them.
6. **Fast surrogate:** vectorised and cached for search. A **randomised parity test** checks surrogate = emulator on random artifacts and random inputs.
6b. **Python or Rust:** with the emulator and surrogate working in Python, profile them on the real tuning store and run the check in `docs/fieldloop/14-python-or-rust.md`. Record the result as `D<n>`; no non-spike Rust without the user's approval. A Rust kernel must pass the same vendor, round-trip and parity tests.
7. **Run API and traces:** triggers with sample index, program and outputs, plus optional per-state traces.
8. **Resource checker and export gate**, wired in now, even before there is anything to export.
9. **The first contact with the device can be early.** Load a trivial vendor example on the bench device (the user flashes), record, and compare. Device = emulator is the first CONFIRMED assumption.

## Gate
- Vendor vectors are byte-exact.
- The parity test passes on at least 1,000 random cases.
- ASSUMPTIONS is listed in STATUS with its count of UNCONFIRMED items.
- The Python-or-Rust decision for the emulator and surrogate is recorded as `D<n>`.

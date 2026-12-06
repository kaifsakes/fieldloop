---
name: hardware-research
description: Stage 1 of fieldloop. Turns datasheets, application notes and papers into the constraint rulebook (what the detector target can compute, number formats, time base, resource limits), the bit-exact emulator spec with vendor test vectors, the open-questions list and bench checks. Use before designing any capture firmware or detector, and when a hardware behaviour question comes up.
---

# Stage 1: Hardware research

**Owner:** hardware-researcher (spawn `fieldloop:hardware-researcher`).
**Method:** `docs/fieldloop/01-hardware-research.md`.
**Rules:** R1–R5, R37.

## Steps
1. List every document in `docs/hardware/datasheets/`. For each part in `PROJECT.md`, check that the datasheet, the application note for its detector or engine, and the reference manual are present. Ask the user for missing ones by exact title.
2. Write `docs/hardware/CONSTRAINTS.md` from the template. **Every row cites document and page.** Cover:
   - signals and units *as evaluated by the target*;
   - number format and quantisation step at typical values;
   - time base and how to measure the real rate;
   - resource limits;
   - allowed and forbidden operations;
   - the acquisition config to freeze.
3. Write `docs/hardware/EMULATOR_SPEC.md`:
   - encoding tables;
   - exact semantics (comparisons, resets, timers, saturation, paging);
   - **the vendor's worked examples as byte-exact test vectors**.
4. Write `docs/hardware/PHYSICS.md`: what the target event should look like *before, during and after* in these signals, from first principles and papers, plus the likely confusers. This is a hypothesis to test, not a detector design (R11).
5. Write `docs/hardware/OPEN_QUESTIONS.md`. Every uncertain behaviour gets an `OQ-<n>`, marked:
   - `ANSWERED [DOC]` (page);
   - `ANSWERED (inferred)` (reasoning);
   - `BENCH` (a concrete test with the expected result).
6. Write `docs/hardware/HARDWARE_CHECKS.md` with the BENCH items as rows: Area | How to verify | Status | Evidence.
7. Have the reviewer check `CONSTRAINTS.md` and `EMULATOR_SPEC.md` through the `design-review` skill.

## Gate
- Every detector-relevant question is ANSWERED or has a BENCH test.
- The vendor examples are identified.
- The reviewer has no blocking items.

Record the gate in STATUS. Hand off to `capture-system` and `emulator`; they can run in parallel.

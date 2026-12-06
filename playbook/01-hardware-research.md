# 1. Hardware research

**Skill:** `hardware-research` · **Owner:** hardware-researcher · **Outputs:** `docs/hardware/CONSTRAINTS.md`, `EMULATOR_SPEC.md`, `OPEN_QUESTIONS.md`, `HARDWARE_CHECKS.md`

## Goal

Know exactly what the target can compute, in which numbers, on which clock, within which limits, before anyone designs a detector. The output is a **rulebook** that every later proposal is checked against, and a **spec** precise enough to build a bit-exact emulator.

## Inputs

- `docs/PROJECT.md`: sensors, detector target, controller.
- Datasheets, reference manuals, application notes, errata, vendor example code.
- Papers on the phenomenon, for physical reasoning, not for thresholds.

## What to do

### 1. Inventory the documents

List every document with its revision and date, and what it covers. Missing documents (errata, app notes) are the first open questions. Do not redistribute vendor PDFs in a public repo; link to them.

### 2. Write the constraint rulebook (`CONSTRAINTS.md`)

One table per topic. Cite a document and page for every row; anything you can't cite goes to open questions.

| Topic | What to pin down | PumpGuard (illustrative) |
|---|---|---|
| **Signals** | Which quantities the detector can read; derived ones; which are computed before or after which filter | I_rms, P_active, PF, AUX (pressure). All after the chip's 50 Hz averaging stage |
| **Operations** | Compare, hold for N ticks, count, integrate, AND/OR, reset; what is *not* available | Compare > or < a threshold; hold; within-window; reset-on-condition. No arithmetic between channels, no averages, no spectra |
| **Number format** | Integer, fixed-point Q-format, float16, int8 with scale; rounding; saturation | Thresholds stored as float16; inputs converted to float16 before comparison |
| **Units** | Raw counts vs physical units; scale factors | I_rms in amps (scale register), AUX in raw ADC counts |
| **Time base** | Tick rate, timer width, when timers start, latency | 50 Hz nominal; timers ≤ 255 ticks; 2 timers per program |
| **Resources** | Programs, states, thresholds, memory, banks/pages | 8 programs, ≤ 6 states each, 3 thresholds each, 512 B in two 256 B banks |
| **Outputs** | How a detection is reported: interrupt, status register, payload | Interrupt pin plus a status word with one bit per program |
| **Loading** | How programs are written, read back, enabled; what is unsafe while running | Write with the sequencer disabled; bank select required; reading program memory while running is not documented, so treat it as unsafe |
| **Acquisition config** | Rates, ranges, filters, gains that the detector depends on | Output rate 50 Hz, current range 20 A, AUX 12-bit. Frozen per R4 |

Add a **forbidden list**: features people will naturally reach for but the target can't compute. For PumpGuard: RMS of pressure, slope, ratio of two channels, FFT, moving average.

### 3. Write the emulator spec (`EMULATOR_SPEC.md`)

Write it as the instruction set the emulator must implement:
- encoding of each instruction or register;
- state-machine semantics: what resets what, what happens on a timer overflow, ordering inside one tick;
- number conversions, with rounding mode.

List the **vendor examples** (worked programs, byte dumps, expected outputs). The emulator must reproduce these first ([06](06-emulator.md)).

### 4. Open questions (`OPEN_QUESTIONS.md`)

One row per question. The status is one of:
- **ANSWERED [DOC]**: with a page citation;
- **ANSWERED (inferred)**: say from what;
- **BENCH**: needs a hardware test, written into `HARDWARE_CHECKS.md`.

Typical questions:
- Is the comparison strict (`>`) or inclusive (`≥`)?
- Does a failed hold reset the whole program, or only the state?
- When does a timer start, on entering the state or on the next tick?
- Do writes past a bank boundary wrap or carry?
- Does the detector see the same filtered data as the log?
- What is the *real* output rate on this board?

### 5. Bench checks (`HARDWARE_CHECKS.md`)

This file is the boundary between what has been seen on silicon and what hasn't. Columns: `Area | Check | How | Result | Confidence`. Seed it with every BENCH question plus:
- measured sample rate (R3);
- read-back of a loaded program;
- interrupt latency;
- that the log and the detector see identical inputs.

### 6. Physical reasoning note

Write half a page on the physics of the event and its confusers: what each one does to each signal, *before*, *during* and *after*. It isn't evidence, but it gives stage 7 hypotheses to test. PumpGuard's note predicted that "after water is lost, the motor unloads: current falls to a low plateau and pressure stays collapsed", and the data later confirmed the plateau.

## Artifacts

```
docs/hardware/
  datasheets/          (user-provided; gitignored in public repos)
  CONSTRAINTS.md       rulebook + forbidden list, every row cited
  EMULATOR_SPEC.md     instruction set, semantics, vendor examples
  OPEN_QUESTIONS.md    OQ-n | question | status | source
  HARDWARE_CHECKS.md   what's been seen on hardware, how, confidence
  PHYSICS.md           before/during/after for the event and each confuser
```

## Gate

- Every detector-relevant question is ANSWERED [DOC] or BENCH with a written test.
- The vendor examples for the emulator are identified.
- The forbidden list exists.
- The reviewer has read `CONSTRAINTS.md`.

## Claude vs human

| Claude (hardware-researcher) | Human |
|---|---|
| Reads everything, cites pages, writes the rulebook and spec, designs bench checks | Supplies documents; runs bench checks; reads back numbers from the board |

Claude is very good at this stage: it reads 600-page manuals end to end and cross-checks them. It is also the stage where a confident guess does the most damage, so every row needs a citation or an OQ number (R5, R34).

## Pitfalls

- **Units off by a constant factor.** A threshold computed in one unit and stored for a register that expects another is wrong by a fixed factor and still "works" in the emulator. PumpGuard nearly shipped pressure thresholds in bar against a register in raw counts. Rule: R2, show every threshold in both forms.
- **Nominal rate.** The PMX-40 says 50 Hz. The real units ran at 48.7 Hz (illustrative). Every timer was about 3 % long until timers were defined in ticks and converted with the measured rate (R3).
- **Undocumented comparison semantics.** The spec didn't say whether the comparison was `>` or `≥`. The emulator assumed `≥`. Device-vs-emulator matching ([10](10-field-verify.md)) later showed it was `>`. Rule: R5, leave it marked UNCONFIRMED until the hardware agrees.
- **Building a detector simulator now.** It's tempting to build "the dry-run detector" in Python straight away. Don't (R11). Build the target's emulator in stage 6. The detector shape comes from data in stage 7.

## Rules

R1, R2, R3, R4, R5, R11, R34, R37.

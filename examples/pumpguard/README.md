# PumpGuard: a full fieldloop walkthrough (fictional)

> Everything here is invented: the parts, the sites, the people, every number. It shows how the loop runs, not a real result.

**Goal.** Detect **dry-run** on small borehole and booster water pumps (1–3 kW): the pump keeps running after its water supply is gone, and the seals and impeller cook within minutes. The detector must:
- alarm within **10 s**;
- stay under **1 false alarm per pump-week of running** (168 running-hours, about 0.6 per 100 running-hours).

**Hardware.**
- A fictional **PMX-40 power-monitor IC**. It measures I_rms, P_active and power factor, and has an AUX ADC wired to a pressure transducer on the discharge line. Inside it is an **event sequencer**: 8 small threshold/timer programs that run on every 50 Hz metering update and raise an interrupt pin.
- An ESP32-class MCU logs to SD, talks BLE to a technician's Android app, and takes A/B over-the-air (OTA) updates over Wi-Fi.

**Team.**
- The human: "the user", an embedded engineer with two technicians.
- Claude agents in the fieldloop roles from [`AGENTS.md`](../../AGENTS.md).

The project ran in **mode B** while the capture system was being built (firmware, app and dashboard sessions in parallel), then **mode A** (lead plus subagents) for research.

The documents referred to below are in this folder:
- [`docs/PROJECT.md`](docs/PROJECT.md)
- [`docs/STATUS.md`](docs/STATUS.md)
- [`docs/DECISIONS.md`](docs/DECISIONS.md)
- [`docs/hardware/CONSTRAINTS.md`](docs/hardware/CONSTRAINTS.md)
- [`docs/hardware/OPEN_QUESTIONS.md`](docs/hardware/OPEN_QUESTIONS.md)
- [`docs/contract/PROTOCOL.md`](docs/contract/PROTOCOL.md)
- [`docs/contract/vectors/protocol.txt`](docs/contract/vectors/protocol.txt)
- [`docs/checkpoints/pattern-researcher.md`](docs/checkpoints/pattern-researcher.md)
- [`research/PREREG.md`](research/PREREG.md)
- [`research/RESEARCH_LOG.md`](research/RESEARCH_LOG.md)
- [`research/RUN_LOG.md`](research/RUN_LOG.md)
- [`research/field/field_report_campaign1.md`](research/field/field_report_campaign1.md)
- [`releases/pg_set_v2/MANIFEST.md`](releases/pg_set_v2/MANIFEST.md)

---

## Stage 0: Spec (`fieldloop`, loop-lead)

**Day 1.** The user ran `/fieldloop:fieldloop` in their existing firmware repo and dropped three PDFs into `docs/hardware/datasheets/`: the PMX-40 datasheet, its sequencer application note, and the pressure transducer sheet.

**The interview.** The lead asked about four things, one at a time:
1. **The pattern.** What counts as dry-run, and what must never be called dry-run.
2. **The success metric.** Alarm latency and the false-alarm budget.
3. **Groups.** What is the natural unit to hold out? The answer was the **site** (one pump installation), because each site has its own pipe run, head and pump model.
4. **Human gates.** Who flashes, who records, and who approves.

**Output.** [`docs/PROJECT.md`](docs/PROJECT.md). The user changed one line: the false-alarm budget was first written "per day" and became "per pump-week *of running*", because the pumps run only 3–8 h a day.

**Gate:** the user approved `PROJECT.md` rev 2.

## Stage 1: Hardware research (`hardware-research`, hardware-researcher)

**The rulebook.** The researcher read the three PDFs and wrote [`CONSTRAINTS.md`](docs/hardware/CONSTRAINTS.md). In short:
- **Signals:** I_rms, P_active, PF and AUX are the only inputs the sequencer can test.
- **Number format:** thresholds are float16.
- **Timers:** at most 255 ticks.
- **Program limits:** 3 thresholds and 2 timers per program, at most 6 states.
- **Memory:** 512 B of program memory in two 256-byte banks.
- **Not computable:** no arithmetic between channels, no averages, no derivatives.

**Open questions.** Twelve questions went into [`OPEN_QUESTIONS.md`](docs/hardware/OPEN_QUESTIONS.md):
- 8 were ANSWERED [DOC] with page citations;
- 4 were marked BENCH, each with a bench test.

Two of them mattered later:
- **OQ-5:** is the threshold comparison `>` or `≥`? The application note's example said "exceeds". The datasheet table said nothing.
- **OQ-9:** does a program load wrap at the 256-byte bank boundary? The datasheet didn't say.

**Emulator spec.** The researcher found four worked program examples in the application note, with their bytes. These became the emulator's acceptance tests (R14).

**Gate:** every detector-relevant question was ANSWERED or BENCH.
- OQ-5 → `ASSUMPTION ≥` (UNCONFIRMED, R5).
- OQ-9 → `ASSUMPTION: auto-increments across banks` (UNCONFIRMED).

## Stage 2: Capture system (`capture-system`, firmware-engineer + app-engineer, mode B)

Three sessions worked in parallel on one tree, using the shared-tree protocol (INTENT → `pull --ff-only` → explicit paths → DONE with hashes):
- **firmware-engineer:**
  - SD logging in a self-describing binary file: header, 512-byte pages with CRC, event records;
  - BLE stream of raw metering words;
  - device-side "verify copy" and "read range" commands;
  - A/B OTA with a trial boot and rollback after 2 watchdog resets.
- **app-engineer:**
  - Android app with site/pump selection and start/stop;
  - live current and pressure;
  - forced-category marks (staged dry-run type, confuser type, "missed dry-run");
  - alarm labelling (real / false / unsure);
  - export: a zip with a manifest.
- **dashboard-engineer** started on the importer against the draft [`DATA_FORMAT.md`](../../templates/DATA_FORMAT.md).

**The contract.** [`docs/contract/PROTOCOL.md`](docs/contract/PROTOCOL.md) went from rev 1 to rev 6 in two weeks (rev 9 by the end of the project). Every row cites the evidence that forced it.
- The app generated the golden vectors ([`protocol.txt`](docs/contract/vectors/protocol.txt)).
- The firmware's real C parser, compiled for the host, byte-matched every one.

**L4 fired three times.** One example is rev 4: the app asked for `seq_start` in every stream frame after a bench recording lost 40 frames at a reconnect and the app couldn't place the next batch.

**Lesson → rule (L6).** The first bench recording "passed" because the phone copy *looked* complete. The lead then had the firmware engineer compare device and phone **sample by sample**: 212 samples were missing around a BLE reconnect.
- A `CORRECTION:` went into `STATUS_LOG`.
- The gate was reworded to "device copy = app copy, sample for sample, or the gaps are refilled from the device".

**Gate:**
- bench recording 7: 41,260 samples, phone = SD after gap-fill, 0 CRC errors;
- vectors byte-match;
- OTA A→B→A seen on hardware, plus a forced rollback.

## Stage 3: Data protocol (`data-protocol`, loop-lead + reviewer)

The lead drafted [`DATA_PROTOCOL.md`](../../templates/DATA_PROTOCOL.md). The reviewer's pass changed four things:
1. **Fix the group roles now (R10):** 6 tuning sites, 2 testing sites, and 1 **sealed holdout site** whose data nobody but the validator touches.
2. **Stage confusers as deliberately as positives (R28):** dead-head (discharge valve closed), normal stop, mains sag, low-demand cycling.
3. **Vary the aftermath:** after a staged dry-run, sometimes let the pump run on, sometimes let the technician stop it, sometimes reopen the inlet partway. The reviewer's reason: "if every staged event ends the same way, you'll learn the ending".
4. **Exposure needs running-hours, not just events:** at least 20 h of normal running per site.

**Staged positives, per site:** 3 × fast suction loss (inlet valve snapped shut), 3 × slow drawdown (inlet throttled over 2–3 min), 2 × air lock (air bled into the suction line).

**Gate:** the user approved. The roster with roles was committed **before the first site visit**.

## Stage 4: Dashboard (`dashboard`, dashboard-engineer)

**Ingest:**
- the zip is stored byte for byte with its SHA-256 (R6);
- each recording's identity is the hash of its sample block, because technicians shared zips over a chat app that renamed them.

**Twelve QA checks:**
- the measured rate within ±1 % of the device's own count;
- gaps;
- saturation;
- stuck pressure channel;
- 10 s of steady running before and after each staged event;
- category present;
- and others.

**Lesson → rule (L6), the measured clock.** QA flagged every recording: the measured rate was **48.7 Hz**, not 50. The PMX-40 derives its update rate from its own oscillator.
- hardware-researcher added it to `CONSTRAINTS.md` [VERIFIED-HW].
- From then on, all timers were kept in ticks and converted to seconds with 48.7 Hz (R3).
- A 5 s timer written as "250 ticks" is really 5.13 s.

**Gaps were never filled (R7).** Site 3's first visit had a 90 s gap from a full phone. It failed QA until the technician refilled it from the SD card through the app.

**Gate:** the user's first real site export imported, deduplicated and passed QA with no manual fixes.

## Stage 5: Label and align (`label-align`, dashboard-engineer)

Technicians press "staged dry-run" when they close the valve, but the dry-run itself starts when the pressure collapses, 1–20 s later. The dashboard snaps each label onto the event in the signal (R12).

**Rule v1** snapped to "the largest pressure drop within 30 s after the press". On 9 of 48 events it landed on the **pressure rebound** after a technician briefly cracked the valve, 4–11 s too late.

**Rule v2** snaps to the *first* fall below 30 % of the running pressure that stays below for 2 s. Confirmed labels are never moved by a re-run.

**Uncategorised marks (R13).** Site 2's technician left 5 marks with no category, and they couldn't be counted as events or exposure. The app was changed to force a category before the mark is saved (contract rev 8).

**Gate:** 48 staged positives and 61 staged confusers confirmed on the signal, snapping rule v2 recorded.

## Stage 6: Emulator (`emulator`, emulator-engineer)

**The emulator** runs the **encoded sequencer bytes**, tick by tick, on the stored raw metering words converted to float16 exactly as the chip does (R14).
- It reproduces all four application-note examples byte for byte.
- A vectorised fast evaluator is used for search. The parity test runs 2,000 random programs on 30 recordings, and the fast evaluator must equal the emulator on every alarm tick (R15).

**Gate:** examples exact, parity green.

## Stage 7: Pattern search (`pattern-search`, pattern-researcher ⇄ validator, loop L2)

**Timelines.** The researcher measured, around each confirmed event and around every confuser, only what the sequencer can test: I_rms, P_active, PF and AUX pressure, their levels, and how long each stayed above or below a level.

**The obvious feature failed.** "Current drops" doesn't separate the classes. Normal stop, dead-head and mains sag all drop current too. A depth-3 tree's first split, in every run, was the **aftermath**: current settles on a low, flat plateau at about **40–60 % of running current** while discharge pressure stays collapsed for **more than 2 s**. A normal stop goes to zero current. A dead-head keeps pressure *high*. A mains sag recovers within a second.

**Two families.** The data had two kinds of dry-run, and each got its own program:
- **pressure-first:** fast suction loss; pressure collapses, then current falls;
- **current-first:** slow drawdown and air lock; current sags before pressure gives way.

**The loop.**
1. The researcher wrote batch proposals in `research/ideas/batchN/`, each idea with a physical reason, and pre-registered the decision rule in [`PREREG.md`](research/PREREG.md) (R24).
2. The validator scored each batch with **leave-one-site-out of the whole selection** (R23) and posted the leaderboard.
3. The researcher read the results and asked the dashboard-engineer for one data view per batch, for example "pressure ripple in the 3 s before the plateau".
4. Picks came from flat regions (R19), with round thresholds (R20) and warm starts (R21).

Everything is in [`RESEARCH_LOG.md`](research/RESEARCH_LOG.md).

**The number that kept everyone honest.** Run 4 found a set with **0 false alarms in-sample**. Leave-one-site-out gave **about 3 per 100 running-hours**. Most of that came from one site whose low-demand cycling looked like a plateau. The in-sample result went into the log labelled "screening".

## Stage 8: Validate (`validate`, validator)

The finalists were named in `PREREG.md` before anything was opened:
- **baseline B0**: 2 programs, one per family;
- **F2**: B0 plus an air-lock program and wider flat windows.

The validator first checked the scorer on the baseline against known numbers. Then, **on the user's go**, it opened the sealed holdout site **once** (R25):

| Set | Holdout dry-runs detected | Holdout false alarms (31 running-h) |
|---|---|---|
| B0 | 4/11 | 2 |
| F2 | 7/11 | 2 |

No retuning after the look. Both false alarms were the same event: a dead-head with a slowly leaking check valve.

## Stage 9: Deploy (`deploy`, emulator-engineer + firmware-engineer)

**Export of F2 as `pg_set_v1`, the first release:**
- `decode(encode) == encode`;
- the emulator equals the fast evaluator on every recording;
- resources within limits.

The emulator-engineer wrote the release manifest with its SHA-256. The firmware-engineer bundled it, and the user ran the OTA from the app.

**L3 fired: the bank boundary.** On the bench unit, before the fleet update, the device reported `load_state = MISMATCH`. The 300-byte set crossed the 256-byte bank boundary, and the chip **does not auto-increment across banks**: OQ-9's assumption was wrong. The response:
1. Field sessions were halted.
2. The cause was reproduced on the bench.
3. The exporter now writes an explicit bank-select at 0x100.
4. OQ-9 became [VERIFIED-HW], with a new row in `HARDWARE_CHECKS`.
5. Re-exported, re-verified, re-OTA'd.

The device then reported the new hash, and read-back was OK.

## Stage 10: Field verify (`field-verify`, field-analyst)

**Campaign 1:** both testing sites, 212 running-hours, 14 staged dry-runs plus challenge blocks. Full report: [`field_report_campaign1.md`](research/field/field_report_campaign1.md).

**Device vs emulator, L3 fired twice.**
1. **Comparison operator.** 3 alarms were emulator-only, each where pressure sat *exactly* on a threshold. The chip compares with `>`, not `≥` (OQ-5). Fixed in the emulator; all past sessions re-verified.
2. **Combined-channel flat test.** The "current flat AND pressure flat" stage almost never passed on the chip. The emulator had treated the combined-channel flat test as one condition, but the chip resets on *either* channel separately. The stage was rebuilt as two per-channel resets.

Also, tail timers on the chip start **2–4 ticks late** after the previous state's exit. Windows got +8 ticks of slack.

**A debug build broke the rules (R37).** One debug build read sequencer memory over SPI while the sequencer ran, to trace state. It produced **phantom alarms from program slots** that weren't even loaded. Its recordings were marked invalid, and R37 went into `CLAUDE.md` §8 for this project.

**Results:**
- false alarms: 4 groups in 212 h = **1.9 per 100 running-hours** (95 % CI 0.5–4.8);
- detection: 10/14.

**Misses by failing stage:**
- **class R** (recovers), 2 misses: a self-clearing air lock, where the pump re-primed before the plateau held;
- **class W** (weak), 2 misses: a soft drawdown, where pressure never fell below the collapse threshold.

**Gate:** device = emulator on every alarm after the two fixes.

## Stage 11: Iterate (`iterate`, loop-lead)

**What went into the tuning store:**
- the testing sites' data stayed testing (R10). Their 4 false-alarm groups weren't added; they named the confusers to stage next at the *tuning* sites (dead-head with a leaking check valve, low-demand cycling);
- the tuning sites' own campaign recordings and their alarms went in as hard negatives.

**Retune.** pattern-search ran batches 5–7 in a second L2 round.

**Every architecture converged.** Three different program layouts all landed on **+4 to 8 dry-runs for +1 to 3 false alarms per 100 h**. The researcher wrote the stop conclusion (R31):

> More search fits noise. The limit is class W (soft drawdown) examples and running-hours at low-demand sites. Need ≥ 12 soft drawdowns from ≥ 3 sites and ≥ 150 h of low-demand running.

**Decision D7.** Release `pg_set_v2`:
- v1 plus the per-channel flat fix and +8 ticks of slack;
- the class W program runs as a **shadow program** (log-only, R29) on every unit, to collect exactly the missing data;
- no live alarm from it.

**Don't change mid-campaign (R30).** v2 goes out *between* campaigns.

**Back to stage 3.** The next campaign adds 4 low-demand sites.

---

## The loops that fired, in one table

| Loop | When | What it changed |
|---|---|---|
| L1 big loop | After campaign 1 | Hard negatives → retune → `pg_set_v2` with a shadow program |
| L2 research | Batches 1–7 | Families, flat aftermath stage, stop conclusion |
| L3 truth | Bank boundary; `>` vs `≥`; per-channel flat | 3 emulator assumptions confirmed or fixed on hardware |
| L4 contract | Revs 4, 7, 8, 9 | Sequence numbers, set hash in each alarm, forced categories, load state |
| L5 design | `DATA_PROTOCOL.md`, OTA design | Group roles fixed early; aftermath varied |
| L6 lesson | "Looks complete", the debug build, uncategorised marks | Sample-for-sample gate, R37 in the project rules, forced category |

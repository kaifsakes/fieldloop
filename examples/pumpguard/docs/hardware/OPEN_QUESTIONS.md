# OPEN QUESTIONS (excerpt)

> Fictional. Owner: hardware-researcher.
> Status values:
> - `ANSWERED [DOC]`: a page is cited;
> - `ANSWERED (inferred)`: reasoned from documents; say how;
> - `BENCH`: needs a bench test, described here;
> - `VERIFIED-HW`: the bench or the field confirmed it.

| ID | Question | Status | Answer / test | Affects |
|---|---|---|---|---|
| OQ-1 | Which signals can a sequencer program test? | ANSWERED [DOC] | IRMS, PACT, PF, AUX (DS p. 31–34) | CONSTRAINTS §1 |
| OQ-2 | Threshold number format? | ANSWERED [DOC] | float16 (AN p. 7, table 3) | Emulator, exporter |
| OQ-3 | Update rate and its tolerance? | **VERIFIED-HW** | Nominal 50 Hz (DS p. 12); measured 48.7 Hz on 9 units | Every timer |
| OQ-4 | Does the AUX path see the same filtered value as the metering log? | ANSWERED [DOC] | Yes, same register (DS p. 34, fig. 8). **The log is the sequencer's view** | Recordings are valid tuning data |
| OQ-5 | Threshold compare: `>` or `≥`? | **VERIFIED-HW: `>`** | AN says "exceeds" (ambiguous). Emulator assumed `≥` (UNCONFIRMED). Campaign 1: 3 emulator-only alarms exactly at threshold. Bench: AUX held at the threshold count, no alarm | Emulator compare op |
| OQ-6 | Does a failed RESET condition restart the whole program? | ANSWERED [DOC] | Yes, back to state 0 (AN p. 8) | Hold-type stages |
| OQ-7 | Timer behaviour on state re-entry? | ANSWERED [DOC] | Reloaded on every entry (AN p. 9) | — |
| OQ-8 | Max program memory? | ANSWERED [DOC] | 512 B (DS p. 41) | Set size |
| OQ-9 | Do program writes auto-increment across the 256 B bank boundary? | **VERIFIED-HW: no** | Not stated. Assumed yes (UNCONFIRMED). The first 300 B set failed read-back (`LOAD_FAIL`). Bench: bytes after 0x0FF land at 0x000 of bank 0 unless `BANK_SEL` is written | Exporter writes `BANK_SEL` at 0x100 |
| OQ-10 | Is reading program memory safe while the sequencer runs? | **VERIFIED-HW: no** | Debug build traced state over SPI → phantom alarms from program slots that held no program. R37 | Debug builds |
| OQ-11 | Interrupt latency from condition to ALERT pin? | BENCH | Test: step the AUX input with a signal generator, scope the ALERT pin. Not yet run; budget 1 tick in the meantime | Latency claim |
| OQ-12 | Does a combined "flat on two channels" condition reset per channel? | **VERIFIED-HW: per channel** | Emulator treated it as one condition; the chip rarely passed the stage in the field. Rebuilt as two resets | Flat stage design |

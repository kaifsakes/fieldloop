---
name: capture-system
description: Stage 2 of fieldloop. Builds the data acquisition system for any device and link: logging firmware with self-describing files, streaming, a capture and labelling app with forced-category marks, the protocol and data-format contract with golden vectors, device-copy verify and gap fill, and OTA with rollback. Use when building or changing anything between the sensor and the exported files.
---

# Stage 2: Capture system

**Owners:** firmware-engineer and app-engineer (spawn `fieldloop:firmware-engineer` and `fieldloop:app-engineer`, or run them as two sessions in mode B).
**Method:** `docs/fieldloop/02-capture-system.md`.
**Rules:** R3, R4, R6, R7, R13, R17, R28, R32, R33, R36, R37, R38.

## Steps
1. **Design first (L5).** The firmware-engineer drafts the sections below in a design doc from `docs/templates/DESIGN_DOC.md` (`docs/design/capture.md`), using requirement IDs FW-n and APP-n:
   - device states;
   - commands and events;
   - the stream;
   - the file format;
   - verify and fill;
   - OTA;
   - the alarm path (ids, ring and replay, storm limit, reconciliation, link-loss marks, operator-only alerts);
   - the detector lifecycle (reload after a reset, state events);
   - the error table.
   
   Run `design-review`. The user approves.
2. **Contract (L4).** Write:
   - `docs/contract/PROTOCOL.md` (bytes on the wire), with a revision table `| rev | change | why (evidence) |`;
   - `docs/contract/DATA_FORMAT.md` (files on disk: header, pages, events, export layout, manifest).
   
   The app-engineer generates golden vectors into `docs/contract/vectors/`. The firmware's real code byte-matches them in host tests.
3. **Build in parallel.**
   - Firmware: logging, stream, measured rate, verify and fill, detector load with read-back (it can be a stub until stage 9), alarm path, OTA with rollback, watchdogs. Host tests run the real C under an instruction-set emulator.
   - App: health, start/stop with labels, live view, forced-category marks, label journal, verify and fill, export with manifest, OTA. Tests run against the vectors and device fakes.
4. **Bench bring-up with the user (human gate).** The firmware-engineer hands over the exact flash command, and the user flashes. Then a scripted bench session:
   - a short recording;
   - a link drop in the middle;
   - stop;
   - verify;
   - export.
5. **Prove it:**
   - the device copy equals the app copy sample for sample, gaps filled;
   - the measured rate is recorded;
   - an OTA to a new version, then a forced rollback;
   - a long soak (≥ 60 min) with 0 sequence gaps on the device copy;
   - power or battery drain per state, and sleep/wake;
   - bench-rig artefacts checked (debugger or USB replug resets).
   
   Add the evidence (recording ids, counts) to `HARDWARE_CHECKS.md`.

## Gate
All of the following:
- the bench recording is device = app (after fill);
- the vectors byte-match both codebases;
- OTA and rollback have been seen on hardware;
- the long soak and the power/sleep checks passed;
- the export imports cleanly in a stub dashboard reader.

Record it in STATUS, with the firmware and app versions and hashes.

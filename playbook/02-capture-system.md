# 2. Capture system

**Skill:** `capture-system` · **Owners:** firmware-engineer, app-engineer (dashboard-engineer for the reader side) · **Outputs:** logging firmware, capture/label app, `docs/contract/PROTOCOL.md`, `docs/contract/DATA_FORMAT.md`, `docs/contract/vectors/`, OTA with rollback, bench scripts

## Goal

Record data you can trust, with labels attached, and be able to update the device in the field. This is the stage people underestimate. A detector is only as good as the recordings, and the loop only closes if new detectors reach devices safely.

## Inputs

- `PROJECT.md`: sensors, controller, link, collection device.
- `CONSTRAINTS.md`: acquisition config (R4), what the detector reads, loading rules.

## What to build

### 2a. Device logging (firmware)

The device keeps **its own complete copy** of every recording. The live stream is a convenience; the device copy is the truth.

**Self-describing log file.** Each file must be decodable alone, years later:

| Part | Contents |
|---|---|
| Header | Format version, device ID, firmware version and hash, **acquisition config** (rates, ranges, filters), **detector set name and hash** (R17), start time (device clock + sync source), session ID |
| Data pages | Fixed-size pages, each with a **sequence counter**, the first sample index, raw samples (sensor LSB, not converted), and a **CRC** |
| Event records | Typed records interleaved with data: start, stop, marks, detector alarms (program mask + sample index), link loss, buffer overrun, low battery, config changes |
| Footer / close | Sample count, measured rate over the session (R3), clean-close flag, statistics |

Checklist:
- [ ] Raw sensor values, not engineering units. Conversion factors go in the header.
- [ ] Every sample has an index, and gaps are detectable from the indices (R7).
- [ ] Overruns are logged as events, never hidden.
- [ ] Timeouts on storage writes are bounded, with a watchdog. A stuck card must not hang the device.
- [ ] Clean close on stop, low battery and fault, in a defined order.
- [ ] Measured sample rate: count samples against the MCU clock and record it.

**Streaming.** Send samples to the collection device in batches, with sequence numbers. Under load, the stream may drop; the log must not.

**Device-copy access.** Let the app verify the phone copy against the device copy (block CRCs) and **fill gaps** from the device. Make full-file download resumable and CRC-checked. Make delete and format two-step (arm, then execute) and IDLE-only.

**Detector mode.** Load the detector set while the detector is disabled, **read every byte back**, and refuse detector mode on a mismatch. Report the set's hash in device info, and each program's role (alarm / info / shadow).

**Detector lifecycle.**
- After **every** sensor reset (brown-out, watchdog, sleep/wake, re-init), reload the set, read it back and **re-enable** it. A sensor that silently comes back empty looks exactly like "no events".
- Log a **detector-state event** on every change: `stopped / running / reloaded / load-failed / storm`, carrying the sample index at which the detector was (re-)enabled. The emulator replays from these indices, and the field analysis excludes the spans where the detector wasn't running.

**Live alarms in the field.** Most field-campaign engineering lives here:

| Mechanism | Must |
|---|---|
| Alarm IDs | Every alarm gets a per-session increasing ID, plus the sample index, program mask, outputs and set hash |
| Alarm ring + replay | The device keeps the recent alarms in a ring. After a link loss, the app asks for everything after the last ID it saw (paged), so nothing is lost or duplicated |
| Storm limit | If alarms come faster than a set rate, the device stops sending each one, logs a `storm` state, and sends a per-second summary (count and program mask) until the storm ends |
| Reconciliation | After the session, the app's alarm list is reconciled with the device log. **The device log wins**; the app keeps only its labels |
| Polled alarm span | If the device polls the detector instead of taking an interrupt, an alarm's true index lies in `[poll index − window, poll index + 1]`. Log the span so matching can use it |
| Marks during link loss | The app stamps marks with its own clock, estimates the sample index from the **measured** rate (R3), and sends them when the link returns. Each mark has a `mark_id`, so resends are deduplicated |
| Late detection | A "missed" mark followed by a real alarm for the same event, within the detection window, is a **late detection**, not a miss plus a false alarm |
| Operator-only alerts | During field sessions the alert goes to the operator, not to the person or system being measured, unless the protocol says otherwise (R38). A cued subject changes the aftermath |

**Log format forward compatibility.**
- Event codes are **append-only**: never reuse or renumber a code.
- Readers decode unknown codes as `UNKNOWN_<n>` instead of failing, so old tools can still read new files.
- A new event code updates the writer, every reader, `DATA_FORMAT.md` and the golden vectors **in one commit**.

**OTA with rollback.**
- A/B images.
- Accept an update only while idle.
- Verify the image (length, hash) before switching.
- Boot the new image in trial mode; roll back automatically if it doesn't confirm (for example after N watchdog resets).
- Make the transfer resumable after a link drop.
- PumpGuard (illustrative): two OTA partitions on the ESP32-class MCU, trial boot, rollback after 2 failed boots.

### 2b. Capture and label app

The app can be a phone app, a desktop tool or a web page; the functions are the same.

| Function | Must |
|---|---|
| Device health | Battery or power, storage, clock, firmware version, **detector hash** |
| Recording | Start/stop, a label template per take (activity, group ID, notes), live view |
| Marks | **Forced category** (R13). Types: event (staged), missed event ("it happened, no alarm": category plus "how long ago"), confuser, pause/block start and end |
| Alarm labelling | Each alarm: real / false / unsure, from a notification or lock screen, quickly |
| Blocks | Unscripted vs challenge blocks (R28), so exposure can be split |
| Journal | An append-only label journal (JSON lines) written as things happen. **On restart the app replays the journal**, so labels and pending marks survive the app being killed |
| Link loss | Reconnect for as long as the recording runs; never give up while the device is recording. Resend pending marks (by `mark_id`) and fetch missed alarms (by alarm ID) on reconnect |
| Alerts | Group alarms that belong to one event into one notification. Operator-only during field sessions (R38) |
| Verify and gap fill | After stop: compare with the device copy, fill gaps, mark the recording VERIFIED or UNVERIFIED |
| Export | One folder or zip per batch: recordings + labels file + journal + `manifest.csv` (file, group, label, start, duration, samples, verified, set hash) |
| OTA | Carries the firmware or detector bundle; installs only while idle |

PumpGuard: the technician app's "Missed dry-run" button forces one of {fast suction loss, slow drawdown, air lock, unsure} and asks "how long ago?" (now, 30 s, 2 min). Alarm notifications show three buttons: Real / False / Unsure.

### 2c. The contract

`docs/contract/PROTOCOL.md` is the single source for every byte on the link: commands, responses, events, stream frames, transfer frames, error codes. It has a revision table:

```
| Rev | Change | Why (evidence) |
| 14  | STATUS gains storage_ok | Bench session 9: card dead, device still reported OK |
```

`docs/contract/DATA_FORMAT.md` is the single source for files on disk: the log format, the app's CSV/export, the labels file, the manifest.

**Golden vectors** (`docs/contract/vectors/`):
- One side (usually the app) generates them from its real encoders. Line format: `<name> <ok|bad> <hex bytes>`, with `# expect:` lines for decoded fields.
- The other side's **real code** (the firmware compiled for the host, see below) parses the same file in its tests.
- A contract change is not done until both sides byte-match the new vectors (loop L4).

### 2d. Host tests of the real firmware code

Compile the platform-independent C (protocol, log format, detector loader, scheduler) for the host, or run it in an instruction-set emulator, and test it with the same vectors and decoders the PC tools use. Re-implementing firmware logic in Python only proves the re-implementation right.

### 2e. Bench scripts

PC scripts that drive the device over its real link (`tools/bench/`): record, verify, download with resume, delete, format, detector mode, OTA (with `--dry` and `--resume`). They give the user a PASS/FAIL table.

## Gate

- [ ] A bench recording of at least 20 minutes: the device copy decodes cleanly, and the app copy is an exact subset (sample for sample), with gaps filled from the device.
- [ ] Golden vectors byte-match in both codebases.
- [ ] OTA in both partition directions, resume after a link drop, and rollback of a deliberately bad image, all seen on hardware `[VERIFIED-HW]`.
- [ ] Detector load + read-back + hash in device info, seen on hardware.
- [ ] A **long soak** (≥ 60 min) on battery or the real power source: no gaps on the device, a clean close, and the watchdog and link recovery seen if they trigger.
- [ ] **Power** measured (or explicitly marked unmeasured): current or battery drain while idle, recording and streaming; sleep and wake behaviour seen on hardware.
- [ ] **Bench-rig artefacts** checked: an attached debugger or programmer can reset the board when cables move or power changes. Detach it for soaks, and don't blame the firmware for its resets.
- [ ] `HARDWARE_CHECKS.md` updated.

## Claude vs human

| Claude | Human |
|---|---|
| Writes firmware, app, contract, vectors, host tests, bench scripts | Flashes (R32), runs bench sessions, installs the app, reports what the device showed |

The firmware-engineer and app-engineer work in parallel against the contract. Run them as separate sessions (mode B, [12-team](12-team.md)).

## Pitfalls

- **"Streaming works" is not "logging works".** PumpGuard's first build streamed fine on the bench, then lost 4 % of samples on the SD card under BLE load. Only the device-vs-app comparison showed it. The fix was bounded storage waits and a watchdog. The gate exists for this.
- **A PASS that wasn't.** A bench run was declared PASS from the app view. The card decode later showed a gap. The status log got a `CORRECTION:` line, and the rule became "PASS needs the device copy decoded" (R34).
- **Flash during a session.** An agent asked the user to flash "when ready"; the user did, during a technician's live recording. New user rule: every flash needs a "device idle" confirmation right before it (R32).
- **A wipe on install.** A debug install command uninstalled the app and wiped its stored recordings. Rule in `CLAUDE.md` §8: name the safe install command; never use the wiping one.

## Rules

R3, R4, R6, R7, R13, R17, R28, R32, R33, R34, R36, R37, R38.

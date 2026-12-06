# 9. Deploy

**Skill:** `deploy` · **Owners:** emulator-engineer (export, release), firmware-engineer (device side) · **Outputs:** `releases/<set>/` (verified export + `MANIFEST.md`, from `docs/templates/RELEASE_MANIFEST.md`), firmware or config bundle, OTA instructions for the user, shadow plan; for third parties, an integration guide and a production data spec (skill `handover`)

## Goal

Put the chosen set on devices so that every alarm from now on can be traced to the exact artifact that produced it, and can be undone.

## Inputs

- The finalist set chosen in stage 8, with the user's decision to deploy.
- The OTA path from stage 2 (A/B, trial boot, rollback).

## What to do

### 1. Export through the gate (R16)

Run `export(set)`. It refuses unless the round trip is identical, the emulator equals the surrogate on every recording, the resources fit, and the bank/page boundaries are explicit. Output: all formats, each with the name, version, SHA-256, max latency and `ASSUMPTIONS`.

### 2. Release manifest (`releases/<set>/MANIFEST.md`)

```
Set:            pg_set_v3   version 3   sha256 9f1c…   (sha8 9f1c2ab4…)
Programs:       P1 pressure-first (alarm), P2 current-first (alarm), P3 late plateau (alarm), P4 soft drawdown (shadow)     bytes 212 / 512
Max latency:    8.2 s at the measured 48.7 Hz (illustrative)
Validation:     LOGO 81 % events, 2.1 FA/100h [0.6, 5.4]; holdout 7/11, 2 FA   → research/RUN_LOG.md Run 17
Acquisition:    unchanged from D4 (50 Hz output, 20 A range, AUX 12-bit)
Emulator:       version, ASSUMPTIONS hash, UNCONFIRMED items listed
Files:          pg_set_v3.h  pg_set_v3.bin  pg_set_v3.json  (sha256 of each)
Changes vs v2:  …
Rollout:        shadow → 2 sites → all
```

### 3. Two ways to deliver a set

| Option | How | When |
|---|---|---|
| **Compiled in** | The set's header goes into the firmware build; firmware OTA | Simplest; every change is a firmware release |
| **Runtime blob** | The set is a small signed blob in its own flash slot: header (magic, format version, name, version, program count, enable mask, rate, max latency, length, SHA-256) + register-write table | Faster iteration; thresholds change without firmware releases |

For a runtime blob, the device:
1. Checks the length, hash, format version, a newer version number, and that the set needs the **same acquisition config** (R4). It rejects the blob otherwise.
2. Stores it in an inactive slot, keeping the current set and a factory set.
3. Activates it **only while the detector is idle**: disable, load, **read everything back**, enable. If any step fails, it falls back to the previous set and reports the error.

### 4. Device-side checks (firmware-engineer)

- Device info reports the active set's **name and hash**, plus the load state (OK / read-back failed).
- Every alarm and every log header carries the set hash (R17).
- Never touch detector program memory while it runs (R37). Debug or trace builds that do so are marked "never for campaign data".

### 5. Bundle and OTA

- The firmware-engineer builds and records the image hash. The app-engineer bundles the image (or blob) into the app with a manifest (version, size, CRC, SHA-256, set hash).
- **The user installs** (R32). Hand them the exact steps and what to check afterwards (device info shows the new set hash; load state OK).
- Field devices get updates only through the field path (the app or the fleet backend), never a bench cable. That way the path you ship is the path you test.

### 6. Shadow and staged rollout (R29)

- **Shadow programs:** load the candidate set in spare program slots with alarms **logged but not raised**. Compare it with the live set on the same events. This gives false-alarm data on real devices at no risk.
- **Staged rollout:** shadow → a few devices → all, with remote rollback.
- **Do not swap the live set mid-campaign** (R30). Start a new campaign with the new set.

### 7. Pre-campaign bench checklist

Before the first field session with a new set or new firmware, run a scripted bench session and record PASS/FAIL in `docs/hardware/HARDWARE_CHECKS.md`:

- [ ] Load + read-back OK; device info shows the set hash and each program's role (alarm / info / shadow).
- [ ] Force a sensor reset (or sleep/wake): the device **reloads and re-enables** the set and logs the detector-state events with the enable index.
- [ ] Link loss mid-session: alarms raised during the gap are replayed by ID after reconnect; marks sent during the gap are deduplicated.
- [ ] Storm: provoke a burst of alarms; the device switches to per-second summaries and logs the storm span.
- [ ] Stall: block storage or the stream briefly; the stall span is logged and excluded later.
- [ ] Back-to-back sessions: stop, then start again at once; the detector starts from reset each time.
- [ ] Device = emulator on every bench alarm.

Then the pilot session from [03](03-data-protocol.md) §5.

### 8. Handover to an integrator and production data collection

When a third party (another team, a customer, a product line) will run the detector on its own hardware, or when the loop moves from research devices to a product fleet, run the `handover` skill (stage 9b; emulator-engineer and loop-lead). It writes two documents from `docs/templates/`.

**`INTEGRATION_GUIDE.md`**: how to run the set correctly on *their* board. It covers:
- the init order and every register or config write;
- read-back and what to do on mismatch;
- interrupt or polling handling and the alarm path;
- error recovery: reload and re-enable after a sensor reset;
- port notes for their MCU and RTOS;
- sensor mounting and orientation, or wiring;
- **re-measuring the sample rate on their unit** (R3), because timers count samples;
- a bench procedure with the **expected output**;
- known pitfalls (R37, bank boundaries).

Every claim is tagged `[VERIFIED-HW]`, `[DOC]`, `[SIM]` or `[ASSUMPTION]` (R34).

**`PRODUCTION_DATA_SPEC.md`**: the minimum data a product must send back so the loop can keep improving the detector. It covers:
- an alarm record (alarm ID, time, sample index, program mask, outputs, **set hash**);
- a raw-sample ring buffer, so a snippet (for example 10 s before to 20 s after) is kept around every alarm and around every "missed event" report;
- outcome capture (confirmed / cancelled / no response);
- an exposure counter per set (hours with the detector running), so false alarms can be expressed per exposure unit;
- reporting from shadow programs;
- consent, anonymised group IDs and retention;
- versioning of the record format;
- staged rollout and remote rollback.

The reviewer checks both documents before they leave the team.

## Gate

- The export passed the gate; the manifest is committed.
- After the user's install, the device reports the new hash with load state OK `[VERIFIED-HW]`.
- A short bench session shows device alarms equal to emulator alarms.
- The shadow and rollout plan is written.
- The pre-campaign bench checklist and the pilot session passed.

## Claude vs human

| Claude | Human |
|---|---|
| Exports, writes the manifest, builds bundles, writes OTA instructions and checks | Approves the release, installs, confirms what the device reports |

## Pitfalls

- **Bank boundary caught on the bench unit.** PumpGuard set v3a (illustrative, 300 bytes) passed every emulator test. On the bench unit, before any fleet update, the read-back compare failed: the export had let writes run past the 256-byte bank boundary without a bank select. The fix went into the export gate (explicit bank select + a register-sequence test), and the fleet update waited for it. Without read-back, the device would have run a corrupted program silently.
- **Silent threshold change.** A threshold was tweaked "just for one site" by editing the header by hand. The alarms from that site no longer matched any known hash in analysis. Rule: every set has a new name, version and hash (R17); hand edits are refused.
- **Debug build in the field.** A trace build that read sequencer memory while running produced phantom alarms from programs that weren't loaded. All its recordings were marked invalid (R37).

## Rules

R3, R4, R16, R17, R29, R30, R32, R34, R37, R38.

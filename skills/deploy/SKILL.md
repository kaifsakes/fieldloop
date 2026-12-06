---
name: deploy
description: Stage 9 of fieldloop. Ships a validated detector to devices safely. Covers the verified export in every format with its hash, the release manifest, compiled-in vs runtime config blob, the firmware or app bundle, the OTA steps for the user, read-back and hash checks on the device, shadow programs and staged rollout with rollback. Use after a release decision.
---

# Stage 9: Deploy

**Owners:** emulator-engineer (export and release) and firmware-engineer (bundle and device side). The user runs every install or OTA.
**Method:** `docs/fieldloop/09-deploy.md`.
**Rules:** R16, R17, R29, R30, R32, R37.

## Steps
1. **Export through the gate (R16):**
   - round trip;
   - emulator = surrogate on all tuning recordings;
   - resources fit;
   - boundary encodings (for example explicit bank or page selects).
   
   Write every needed format with the set name, version and SHA-256.
2. **Release manifest:** `releases/<set>/MANIFEST.md` from `docs/templates/RELEASE_MANIFEST.md`, with each program's role (alarm / info / shadow), with hashes, validation numbers with evidence tags, max latency, change notes, the shadow plan and the rollback path.
3. **Delivery choice** (record it as a decision):
   - compiled into firmware: firmware OTA;
   - or a runtime blob: the app or backend pushes it, the device verifies it, stores it in an inactive slot and activates it only when idle.
4. **Bundle.** The firmware-engineer builds and host-tests, then packages (bundle manifest with version, size and hash). The app-engineer updates the app bundle if the app carries the firmware.
5. **Hand the user the exact steps:**
   - how to install the app or bundle;
   - how to run the OTA;
   - what must be idle;
   - what the device info should then show (set name + hash, load state OK).
6. **Verify on the device:**
   - read-back OK;
   - the hash matches;
   - a short bench session where device = emulator.
   
   If read-back fails, stop and run the truth loop (L3).
7. **Pre-campaign bench checklist** (the user runs it, you check the evidence):
   - load and read-back;
   - reload and re-enable after a forced sensor reset;
   - link-loss alarm replay;
   - storm limit;
   - stall and detector-off spans logged;
   - back-to-back starts from reset.
   
   Then the **pilot session** from `DATA_PROTOCOL.md`.
8. **Shadow first (R29).** New candidates run log-only alongside the live set when the target has room. Then a few devices, then all.

## Gate
- The device reports the new hash and its load state is OK.
- The bench checklist and the pilot passed; the bench session matches the emulator.
- If a third party will ship it: run `handover`.
- STATUS shows what's on each device.
- The field campaign can start, with the set frozen for its duration (R30).

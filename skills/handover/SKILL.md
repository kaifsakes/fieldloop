---
name: handover
description: Stage 9b of fieldloop. Packages a validated detector for a third party (another team's board, firmware, app or backend). Covers an integration guide whose every claim carries an evidence tag, a bench procedure with expected output, and a production data-collection spec that keeps the loop running on their fleet (alarm records, raw snippets, outcomes, exposure, shadow programs, consent). Use when someone else will ship the detector.
---

# Stage 9b: Handover to an integrator

**Owners:** emulator-engineer (the package) and loop-lead (the spec and the conversation with the integrator). The reviewer checks it before it leaves.
**Method:** `docs/fieldloop/09-deploy.md` (handover section).
**Rules:** R3, R4, R16, R17, R29, R34, R37.

## Steps
1. **Release package.** Use `releases/<set>/` as built by `deploy`: every format plus MANIFEST.md. Nothing unverified (R16).
2. **Integration guide.** Fill `docs/handover/INTEGRATION_GUIDE.md` from `docs/templates/INTEGRATION_GUIDE.md`, and tag every claim `[VERIFIED-HW]`, `[DOC]`, `[TUNED]` or `[ASSUMPTION]`. It covers:
   - the sensor and acquisition configuration that must match (R4);
   - the init order;
   - loading with read-back;
   - enabling;
   - interrupt or alarm handling;
   - reload after a sensor reset;
   - error recovery;
   - what never to do while running (R37);
   - porting notes for their hardware (pins, buses, mounting or wiring, orientation or polarity);
   - **re-measuring the sample rate on their unit** (R3), and what to do if it differs;
   - a bench procedure with the exact expected output;
   - known pitfalls.
3. **Production data spec.** Fill `docs/handover/PRODUCTION_DATA_SPEC.md` from the template: the minimum data their fleet must return so the loop can continue. That is:
   - alarm records with the set hash;
   - raw snippets around alarms and around "missed" reports;
   - outcomes;
   - exposure per set;
   - shadow-program hits;
   - metadata;
   - consent and retention;
   - the set update path (compiled-in vs runtime blob) and staged rollout.
   
   List explicitly what *not* to collect.
4. **Review.** Spawn `fieldloop:reviewer` on both documents. Fix the blocking items.
5. **The user approves and sends.** The lead records `D<n>`. A version bump of either document is a new handover.
6. **Integrator bench check.** When their bench output comes back, compare it with the expected output, and add the result to `HARDWARE_CHECKS.md` under their unit.

## Gate
- Both documents are approved by the user.
- The integrator's bench output matches the expected output, or the mismatch has gone through the truth loop (L3).

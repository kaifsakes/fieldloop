# The rules

Every rule here exists because breaking it cost something on a real project. Each one has an ID, a reason, and what to do. Agents cite these IDs in decisions, reviews and run logs (for example "rejected: violates R18").

Rules are grouped by the stage where they bite first. Several apply across stages.

**Waivers.** The user may waive a rule for a named case, for example to switch the detector mid-campaign for an urgent fix. Claude never waives a rule on its own and never deviates silently. A waiver is a decision `D<n> WAIVER R<n>` that records:
- the scope (which devices, sessions, dates);
- the risk;
- what is lost (for example: "campaign data is split by detector hash and the halves are not pooled").

Analyses then follow the waiver: the field-analyst splits results by hash, and the validator marks affected numbers.

---

## Target hardware (stage 1)

**R1. Know the target before designing the detector.** Before writing any detector code, read the datasheets and application notes and write the constraint rulebook (`docs/hardware/CONSTRAINTS.md`). It covers:
- what the target can compute (signals, operations);
- in which number format and units;
- on which time base;
- within which memory, program and timer limits.

*Why:* a pattern the target can't evaluate is worthless, however well it separates the data. Finding that out after the search wastes the search.

**R2. Detect only with what the target computes, in its own number format and time base.** Features, thresholds and timers are expressed exactly as the target evaluates them:
- fixed-point or float16 steps;
- timers counted in samples, not seconds;
- units the hardware uses (for example raw ADC counts, not volts; Q15 fractions, not percent).

Show every threshold both in engineering units and in the exact stored value.
*Why:* a unit or quantisation mismatch silently ships a threshold that is wrong by a constant factor.

**R3. Measure the real clock.** Count samples against a reference clock on the real device, and store the measured rate in every recording. Keep timers in samples; convert to seconds with the measured rate.
*Why:* nominal and real sample rates often differ by 1–7 %. Every timer and window inherits that error.

**R4. Freeze the acquisition configuration.** Once data collection starts, these are fixed:
- sample rate;
- range and full scale;
- filters;
- gains;
- the analogue front-end.

Changing any of them invalidates every recording and every tuned threshold. A change gets a decision record and a new dataset.

**R5. Write assumptions down as assumptions.** Anything the documents don't state but the emulator has to decide goes into an `ASSUMPTIONS` list, marked UNCONFIRMED. Typical examples:
- reset semantics;
- what happens at a memory page boundary;
- timer start latency.

Each item becomes CONFIRMED only when the device agrees (R27).

## Data (stages 2–4)

**R6. Content-address the raw data and keep the originals.**
- Store every imported file byte for byte, with its SHA-256.
- Identify each recording by a hash of its sample block, not its file name. File names change when data is shared through chat apps and email.

**R7. Never bridge gaps, resample or filter stored data.**
- Missing samples have no row.
- Gaps are shown, not interpolated.
- Analysis views may filter; the store never does.
- A gap near a labelled event fails that recording until it is recovered from the device's own copy.

**R8. QA gates every recording.** Run per-recording checks (rate, gaps, duration, saturation, stuck channel, lead-in and lead-out, metadata) with pass/warn/fail results, versioned so they re-run when the checks change. A failed recording is fixed or excluded, never silently kept.

**R9. Synthetic data lives in its own store.** Synthetic data is for testing tools only. Never mix it into a real dataset. Never quote results from it as evidence about the real world.

**R10. Fix tuning and testing roles before the data exists.**
- Assign each group (subject, site, machine, room, unit) to *tuning* or *testing* before its first recording.
- Testing data never feeds tuning.

**R11. Don't build detector-shaped tooling before you have data.** A simulator that assumes the detector's shape invites fitting the data to that shape. Build the emulator of the *target* (stage 6), not of a guessed detector.

## Labels (stage 5)

**R12. Labels go on the event in the signal, not on the human's button press.**
- Human marks are late, early or ambiguous.
- Snap each label onto the most likely event in the sensor data, using an explicit, versioned rule.
- Never let two labels share one event.
- Confirmed labels are never moved by a re-run of the proposer.

**R13. Every mark has a category.** An uncategorised mark can't be counted as an event or as exposure, so it is lost data. The app must force a choice.

## Emulator and artifacts (stages 6 and 9)

**R14. The emulator is bit-exact and runs the deployed artifact.**
- It executes the exact bytes, register writes, fixed-point code or model weights that will be loaded on the device.
- It does not run a re-implementation of the idea.
- It reproduces every worked example in the vendor documents byte for byte.

**R15. A fast surrogate needs a parity test.** If search uses a faster vectorised evaluator, a test must show it equals the bit-exact emulator on randomised inputs and programs. The test runs before every search.

**R16. Export is refused unless the emulator verifies it.**
- `decode(encode(x)) == x`;
- the emulator equals the fast evaluator on every recording;
- resource limits hold.

Only then is the artifact written, with its SHA-256.

**R17. Artifacts are identified by hash everywhere; nothing changes silently.**
- Every detector set has a name, a version and a hash.
- The hash appears in the build, the device info, every recording header and every alarm.
- The analysis refuses to compare a device against an emulator running a different hash.

## Search (stage 7)

**R18. Seed from the data; don't fit the final values to it.** Decision-tree cut points and feature quantiles *seed* the search grids. They are not the answer.

**R19. Pick from a flat region, not a peak.**
- Among candidates within a small tolerance of the best, choose the one whose neighbours (adjacent values of one setting at a time) keep the most performance.
- A neighbour over the false-alarm budget scores zero.

**R20. Prefer round, physically motivated thresholds and coarse grids.** A round "the line is quiet" threshold generalises better than a fitted 0.3172.

**R21. Warm-start from earlier winners.** Re-inject every previous run's chosen configuration into the next search. A search that loses a known-good point has regressed.

**R22. An added component must earn its place.**
- A new program, rule or feature must add true detections from at least two groups.
- On a tie, the simpler set wins.
- Removing components after seeing validation results is itself a selection; log it.

## Validation (stage 8)

**R23. The headline number is leave-one-group-out of the whole selection procedure.**
- Hold out a whole subject, site or machine.
- Re-run *everything* (seeding, search, picking) without it.
- Report the pooled held-out result.
- In-sample numbers are for screening only and are labelled as such.

**R24. Pre-register decision rules and log every deviation.** Before a batch runs, write what result would make you keep, drop or stop. If you change the rule afterwards, the run log says so and why.

**R25. Look at the holdout once.**
- State the finalists in advance.
- Validate the scorer on the baseline first.
- Then look.
- No retuning after the look.

**R26. Report false alarms per hour of exposure, with an upper bound.**
- The unit is the alarm group: alarms within a merge window count as one.
- Exposure excludes staged events, marks and pauses.
- Report exact Poisson (Garwood) 95 % bounds.
- Report label-uncertainty bounds: lower = false only, upper = false + unsure + not seen.
- Always state how many testing groups the rate comes from. Zero false alarms in two hours still allows a rate of about 1.8 per hour.

## Field (stage 10)

**R27. Device-vs-emulator agreement is a gate.**
- Replay every field recording through the emulator and match the alarms one to one.
- Any unexplained disagreement halts new field sessions until it's explained.
- The device's own log (card, flash) is the source of truth.

**R28. Make the field test adversarial.**
- Include challenge blocks of known confusers.
- Vary what happens *after* the event, so the detector isn't flattered by a perfectly clean aftermath.
- Report unscripted and challenge rates separately.

**R29. Shadow before live, then stage the rollout.**
- Run candidate detectors in log-only mode on real devices.
- Compare them with the live set on the same events.
- Promote to a few devices, then all.
- Keep remote rollback.

**R30. Don't change the deployed set mid-campaign.** Changing programs during a campaign splits the data into incomparable halves. Retune between campaigns.

**R31. Know when to stop searching.** When every architecture converges on the same trade-off, more search fits noise. Write the conclusion down: "the bottleneck is data", and say which data.

## Team (all stages)

**R32. Humans hold the irreversible and physical gates.** Only the human:
- records and labels;
- flashes boards;
- installs on devices;
- publishes releases;
- opens the holdout;
- approves designs.

The hooks block agents from flashing. Agents always hand the human the exact command.

**R33. Contracts are canonical, single-sourced and tested.**
- The protocol and data format between device, app and dashboard live in one document with a revision table, whose "why" column cites evidence.
- Golden vectors are generated by one side and byte-matched by the other side's real code.

**R34. Every claim carries its evidence level.** Tag claims:
- `[VERIFIED-HW]`: seen on the device;
- `[SIM]`: emulator;
- `[DOC]`: datasheet;
- `[TUNED]`: from search;
- `[ASSUMPTION]`.

A wrong claim is retracted loudly: a `CORRECTION:` line in the status log, and the lesson becomes a rule.

**R35. Checkpoint before you run out of context.** Every role keeps a resume file. Write it before a long task, when context is getting full, and before you stop. A new session must be able to continue from `STATUS.md` plus its checkpoint alone.

**R36. Ownership by path.**
- Each role commits only its own paths and the shared-document rows it owns.
- Shared state changes are announced (INTENT), pulled fast-forward only, committed with explicit paths, and confirmed (DONE, with commit hashes).

**R37. Never touch the running detector's memory to debug it.** Debug or trace builds that read or write the detector's program memory while it runs can corrupt it. Such builds are marked never-for-campaign-data, and their recordings are invalid.

**R38. Don't cue the people being measured.** During field sessions, the person or operator whose behaviour is being measured must not be alerted by the detector unless the protocol says so. Route alarms to an operator-only view. A cued person changes what happens after the event, and that is exactly what the detector is judged on.

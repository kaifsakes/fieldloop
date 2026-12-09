---
name: pattern-search
description: Stage 7 of fieldloop. Finds the pattern through the research loop (L2) between the pattern-researcher and the validator. Covers event timelines in target-computable features, a shallow tree to form hypotheses, event families, pre-registered batches of proposals, scoring with leave-one-group-out, a leaderboard, tried-and-failed, data requests and an explicit stop rule. Use when there is labelled data and a working emulator.
---

# Stage 7: Pattern search (research loop L2)

**Owners:**
- pattern-researcher proposes (`fieldloop:pattern-researcher`);
- validator scores (`fieldloop:validator`);
- dashboard-engineer answers data requests.

**Method:** `docs/fieldloop/07-pattern-search.md`.
**Rules:** R2, R18–R24, R31.

## Preconditions
- The tuning store is built from tuning-role groups only.
- The emulator gate has passed.
- The parity test is green.

## One turn of the loop
1. **Researcher: timelines.** Measure every positive and every candidate confuser in target-computable quantities. Fit a shallow tree. Write the hypotheses in `RESEARCH_LOG.md` with their physical rationale. Identify event families.
2. **Researcher: batch.**
   - `research/ideas/batchN/gen_batchN.py` → `pool.json`.
   - Coarse, round grids seeded from quantiles and tree cuts, earlier winners re-injected.
   - Draft the decision rule as a `PR-<n>` entry for `research/PREREG.md` (the validator locks it).
3. **Validator: check, then run.**
   - The PREREG entry must be concrete.
   - The parity test must be green.
   - Run the batch (resumable) → `research/runs/batchN/results.jsonl`. If it misses its time slot, ask the emulator-engineer to run the Python-or-Rust check (`docs/fieldloop/14-python-or-rust.md`); don't shrink the pre-registered batch to fit.
   - Then choose a flat region, run the combination search with eligibility rules, and **leave-one-group-out of the whole selection**.
   - Write `RUN_LOG.md`.
4. **Researcher: read.**
   - Update the leaderboard (held-out first; in-sample labelled screening) and tried-and-failed.
   - Classify the misses by failing stage.
   - Write corrections.
   - Make data requests where physics is unclear.
5. **Lead: decide.** Another batch, an architecture comparison (baseline reproduced through the new architecture first; host-cost column), or stop. A winning architecture goes through design-review before firmware work.

## Stop rule (R31)
When every architecture converges on the same trade-off, the researcher writes the conclusion:
- the limit;
- the data that would move it (event types, counts, groups);
- what to try then.

The lead records it as a decision.

## Gate
- Candidates for stage 8 are named in PREREG.
- The leaderboard and RUN_LOG are current.
- No in-sample number is quoted as a result.

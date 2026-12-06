---
name: validate
description: Stage 8 of fieldloop. Produces the result you can claim. Covers leave-one-group-out of the whole selection procedure as the headline, false alarms per exposure hour with Garwood Poisson bounds and label bounds, finalists stated in advance, and the sealed holdout opened exactly once on the user's go. Use before any release decision.
---

# Stage 8: Validate

**Owner:** validator (spawn `fieldloop:validator`).
**Method:** `docs/fieldloop/08-validate.md`.
**Rules:** R23–R26, R32.

## Steps
1. **Headline.** Leave-one-group-out of the whole pipeline (seeding, search, flat choice, combination) for each finalist and for the deployed baseline. Pool the held-out results.
2. **Rates and bounds.**
   - Detections by type and group.
   - False alarms per exposure hour, with Garwood 95 % bounds.
   - Label bounds (lower and upper).
   - Exposure hours and group count.
   - Write explicitly whether the exposure can test the budget.
3. **Latency.** Worst-case detection latency from the artifact's timers, against the requirement.
4. **Finalists.** At most 2–3, named in `PREREG.md` with the rule for choosing between them *before* the holdout.
4b. **Leak check:** no holdout group id appears in `data/`, the tuning store or any earlier run.
5. **Holdout scorer check.** Run the scorer on the baseline only, using a non-holdout copy of the pipeline, to prove it works.
6. **Ask the user (human gate):** "Open the holdout once for finalists X, Y and baseline B? Nothing is retuned afterwards." Wait for yes. The user creates `.fieldloop/holdout_open` (the hook otherwise blocks reads of `holdout/`).
7. **Run once.** Record the result in `RUN_LOG.md` and STATUS. Then the user deletes `.fieldloop/holdout_open`.
8. **Recommend** to the lead, with the evidence tags. The user decides the release (`D<n>`).

## Gate
- The headline and holdout numbers are recorded.
- The release decision is written down by the user, even if the decision is "don't release".

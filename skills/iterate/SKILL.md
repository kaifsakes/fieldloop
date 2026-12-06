---
name: iterate
description: Stage 11 of fieldloop, the big feedback loop (L1). After a field campaign, decide what the next turn of the loop is (more or different data, a retune, an architecture change, or stop) from the field report and research log. Updates the tuning store, records lessons as rules, and plans the next campaign. Use at the end of every field campaign.
---

# Stage 11: Iterate (feedback loop L1)

**Owner:** loop-lead, with field-analyst, pattern-researcher and validator.
**Method:** `docs/fieldloop/11-iterate.md`.
**Rules:** R10, R23–R27, R29–R31, R34.

## Steps
1. **Gather:**
   - the field report;
   - the RESEARCH_LOG stop conclusion, if any;
   - RUN_LOG;
   - the open truth-loop items;
   - the corrections in STATUS_LOG.
2. **Lessons (L6).** For every slip, retracted claim or bug that reached hardware, write the root cause and the rule that prevents it. Put the rule in `CLAUDE.md` §8, a role's checkpoint, or (if it's general) propose it upstream to fieldloop.
3. **Decide the next turn.** Recommend one option to the user, with its evidence:

   | Evidence | Next turn |
   |---|---|
   | Device ≠ emulator unresolved | Nothing else until the truth loop closes |
   | Misses concentrated in one class that the target *can* express | Retune: back to stage 7 with the hard negatives and the new positives |
   | Misses the target *can't* express with the current architecture | An architecture comparison (stage 7, baseline reproduced first), then design-review for the winner (firmware and emulator work) |
   | A class the target can't separate within the budget at all | Change the **alarm policy**: tiers (a prompt, then escalation), info-only programs with their own budget, or a cancel window. Design-review, then the user decides |
   | Exposure too small to test the budget, or every architecture converged (R31) | **More data**: back to stage 3 with a specific request (types, counts, groups, hours) |
   | Budget met with margin on testing groups and the holdout | Stop tuning; widen the rollout (shadow, then staged) |

4. **Record** the decision as `D<n>`, with the evidence and what would change it.
5. **Prepare the next campaign.**
   - Update `DATA_PROTOCOL.md` and the roster. New groups get roles before recording.
   - Keep the deployed set frozen for the campaign (R30).
6. **Update STATUS:** loop turn number, current release hash, next stage, human asks.

## Gate
- The decision is recorded.
- The tuning store is updated.
- The next stage has started or is scheduled with the user.

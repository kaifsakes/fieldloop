# 7. Pattern search

**Skill:** `pattern-search` · **Owners:** pattern-researcher (proposes), validator (scores) · **Outputs:** timelines, hypotheses, batch proposals, `research/RESEARCH_LOG.md`, leaderboard, stop conclusion

## Goal

Find a signature that separates the events from the confusers and everyday exposure, **using only what the target computes** (R1, R2), and that holds up on groups it has never seen.

## Inputs

- Confirmed events (stage 5) on tuning groups only (R10).
- Everyday exposure from tuning groups.
- `CONSTRAINTS.md` and the forbidden list; the emulator and surrogate (stage 6).
- `research/PREREG.md`: rules written before each batch (R24). The pattern-researcher drafts each `PR-<n>` entry; the validator (who owns the file) checks it and locks it before the run.

## The procedure

### 1. Measure timelines

For every event, and every everyday "candidate" (a moment that looks a bit like an event: for PumpGuard, any current drop of more than 20 %), measure **target-computable** quantities around the anchor:

| Quantity | PumpGuard (illustrative) |
|---|---|
| Peak or trough of each signal, and when it happens | Min I_rms after the anchor; time to reach it |
| Durations | Ticks with pressure below threshold; ticks with current inside a band |
| Ordering | Did pressure or current move first? Lag in ticks |
| Aftermath | Plateau level as a fraction of running current; how long the plateau holds |

Express each one in stored-value terms (float16, ticks), and show the units.

### 2. Look before you search

- Event-aligned overlays per type, and vs each confuser.
- Distributions per class.
- Write the first **hypothesis** in words, with its physical reason, in `RESEARCH_LOG.md`.

PumpGuard, illustrative: *"The current drop does not separate. Normal stops and voltage sags drop just as fast. The aftermath does: after a dry run, current settles onto a low, flat plateau (about 40–60 % of running current) while pressure stays collapsed for more than 2 s. A normal stop goes to zero; a sag recovers within 1 s; a dead-head keeps pressure high."*

### 3. Shallow tree to seed, not to decide (R18)

Fit a depth-2 or depth-3 decision tree (Gini, balanced class weights) on the timeline features. Use its **cut points as grid seeds**, and its first split as a strong hint of what matters. Never ship the tree's numbers as thresholds.

### 4. Families

Different ways the event happens often need different programs. Split the positives into **families** by rule, with reasons. PumpGuard (illustrative):
- **pressure-first** (fast suction loss: pressure collapses, then current settles);
- **current-first** (slow drawdown: current sags into the plateau while pressure drifts down).

The split varies by site. Some sites are mostly one family, which is another reason to validate by group.

### 5. Templates

A template is a program shape the target can run, written as stages:

```
stage  signal   op   threshold   mode      n (ticks)
1      AUX      <    T1          within    W1         # pressure collapses
2      I_rms    in   [T2,T3]     hold      H1         # current on the plateau
3      AUX      <    T1          hold      H2         # pressure stays down
```

`compile(stages) → program bytes`. Each family gets one or a few templates. Check templates against the resource limits before searching.

### 6. Seeded coarse grid, then refine

- **Coarse grid** per template, seeded from feature quantiles of that family, the tree cuts, and a short physical ladder of round values (R20). Cap it (for example a few thousand points), and snap every value to the target's number format.
- **Warm start** (R21): add every previous run's chosen configuration to the grid.
- **Refine** each family by coordinate search: a few values between grid neighbours, 1–2 rounds.

### 7. Scoring

For each configuration, compute on tuning data:
- detected events per type (an alarm inside `[anchor − pre, anchor + post]`);
- false alarms on exposure (alarms merged within a merge window, for example 2 s plus the max latency);
- latency.

Score through the surrogate, or through the emulator for unsupported shapes, never through anything else (R14, R15).

### 8. Pick from a flat region (R19)

Among the points within one event (or 3 %) of the best detection, and at most one more false alarm, at or under the false-alarm budget, choose the point whose **neighbours** (one setting moved one grid step) keep the most detection. Use min + mean over neighbours; a neighbour over budget counts as 0. A sharp peak is a fit to noise.

### 9. Combine programs

Run family programs side by side (OR-ed on one output). Alarms within the merge window count once. Then:
1. Drop programs that add no detections.
2. While over budget, halve the false-alarm share of the noisiest family and re-pick.
3. While under budget, loosen the family with the most misses.

### 10. Research batches (loop L2)

Once the baseline exists, improvements come in **batches**:

```
research/ideas/batchN/
  gen_batchN.py     generates proposals (self-tested with the encoder)
  pool.json         list of proposals or a sweep spec {base, vary: [...]}
  README.md         ideas, physical rationale, pre-registered rule for this batch
```

The **validator** scores the batch with a resumable runner:
- multiprocess;
- one JSON line per proposal;
- detections by type, false alarms by activity, latency, misses list, per-program detail;
- skips names already scored;
- writes a status file.

Then a **combination search** (beam search over single-program results) builds sets within the resource limits and false-alarm caps, with **eligibility rules**:
- flat region (≥ 50 % of neighbours as good, counting only adjacent values of one setting);
- an added program must add events from ≥ 2 groups (R22);
- simpler wins ties.

The headline for every candidate set is **leave-one-group-out of the whole selection** ([08](08-validate.md)).

### 10b. Architecture comparison batch

Sometimes the limit is the detector's *structure*, not its thresholds. Examples: one big program vs several small ones, a fast front program that lets the host start slower "tail" programs, or host-side sequencing of on-sensor detectors. Compare architectures as a batch of its own:

1. **Reproduce the baseline first.** Express the deployed set in the new architecture and show it gives *exactly* the same alarms on every recording. If it doesn't, the emulation of the new architecture is wrong, and nothing it scores counts yet.
2. **Same rules for everyone.** Every architecture is scored under identical leave-one-group-out, merge windows, budget and eligibility rules.
3. **Count the host's cost.** Add a leaderboard column for the MCU or host cost: interrupts or wake-ups per hour of normal operation. An architecture that saves a detection but wakes the MCU thousands of times an hour may not be worth it.
4. **Specify host-side scheduling exactly.** Write it into `docs/hardware/EMULATOR_SPEC.md` before scoring: whether a host-started program begins from a fresh state on enable, and its start lag **as a range** (measured, not assumed). The emulator models the whole range; a candidate must work at both ends.
5. **Change through design review.** A winning architecture changes firmware and the emulator. It goes through `design-review` (L5) and is shadowed before it alarms (R29).

### 11. The research log

`research/RESEARCH_LOG.md` keeps:
- **RESUME HERE**;
- **Safeguards** (the user's pre-registered rules);
- **Leaderboard**: `| Rank | Set | LOGO events | LOGO FA/100h (95 % UB) | In-sample (screening) | Bytes | Host cost (wake-ups/h) | Source |`;
- **Tried and failed (don't repeat)**;
- **Ideas**: `### Idea N: <name> (<date>)` with the physical rationale and a data request if needed;
- **Batch plans and results**;
- **Recommendation for the user**.

### 12. Data requests

When a hypothesis needs a measurement, the researcher asks the dashboard-engineer (loop L2), for example: "pressure ripple in the 2 s before vs after the anchor, per family". The dashboard-engineer answers from tuning data only, in `research/data_requests/` (which it owns). The researcher quotes the numbers in the log.

### 13. Stop (R31)

Stop searching when every architecture you have tried converges on the same trade-off. PumpGuard, illustrative: *"all architectures land at +3–6 detected events for +2–4 false alarms per 100 h."* Write down that the limit is data, and **which data**: "more running hours from more sites; at least 12 self-clearing air locks from at least 3 sites before class R is reopened".

## Gate

- Candidates scored under pre-registered rules.
- The leaderboard headline is leave-one-group-out.
- Finalists named for stage 8, or a stop conclusion written.

## Claude vs human

| Claude | Human |
|---|---|
| pattern-researcher: hypotheses, templates, batches, log. validator: scoring, combination search, LOGO | Sets the safeguards and the budget, suggests ideas, decides when to stop |

Claude is fast here, and that is the risk. Ten thousand configurations is nothing. The safeguards (R18–R24) are what keep that speed from turning into overfitting. In practice the **user** wrote the safeguards; the skill makes them defaults.

## Pitfalls

- **The obvious feature.** "Current drops when it runs dry" was true and useless: every normal stop does it too. Only the aftermath separated (illustrative: drop-only detection caught 95 % of dry runs at ~90 false alarms per 100 running-hours).
- **A retracted claim.** "Pressure never drops below 30 % in normal running" was written, then retracted. The number was the *highest* per-site minimum, not the lowest. `CORRECTION:` line, and the hypothesis was re-tested.
- **The in-sample leaderboard.** Batch 1 showed sets with 0 false alarms in-sample. Leave-one-site-out gave about 3 per 100 h for the same sets. The in-sample column is now labelled "screening".
- **Warm start missing.** Run 4 picked a worse program than Run 3, because the seeded quantiles moved and the old winner fell off the grid. Warm start was added (R21).
- **A grid that grew unbounded.** Crossing every axis around every warm point grew the grid 100×, made it 20× slower, and it did worse held out. Use points, not axes.
- **A fitted threshold vs a round one.** A fitted plateau band of 0.47–0.58 of running current lost to a round "0.4–0.6" when validated on new sites (R20).
- **A single-site idea.** An "air-lock retry" program added 3 events, all from one site. Its false alarms appeared on another site in leave-one-out. Now: ≥ 2 groups (R22).

## Rules

R1, R2, R10, R14, R15, R18, R19, R20, R21, R22, R24, R31.

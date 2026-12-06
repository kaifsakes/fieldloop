# 8. Validate

**Skill:** `validate` · **Owner:** validator · **Outputs:** `research/RUN_LOG.md` entries, leave-one-group-out results, finalists, the one-time holdout result

## Goal

A number you can quote: how the **selection procedure** performs on groups it never saw, with honest uncertainty. The validator is independent of the pattern-researcher. It never proposes, and the researcher never scores.

## Inputs

- Candidate sets and the procedure that produced them (stage 7).
- `research/PREREG.md`: decision rules written before the run (R24).
- Testing groups and the sealed holdout (R10).

## The procedure

### 1. Pre-registration (R24)

Before a run or batch, write in `research/PREREG.md`:

```
## PR-7 (2025-…) batch 3: plateau-only programs
Question:  does a plateau-only program add slow drawdowns without false alarms?
Keep if:   LOGO adds ≥ 3 events from ≥ 2 sites at ≤ +1 FA/100h (95 % UB ≤ 5/100h)
Drop if:   otherwise
Stop if:   no config reaches ≥ 4/7 class-W misses at ≤ 5 FA/100h → class W closed until ≥ 12 events from ≥ 3 sites
Finalists for holdout (if any): named here before the holdout is opened
```

Deviations afterwards are logged in the run entry with the reason. "Removing a family after seeing LOGO" is a deviation (R22).

### 2. Leave-one-group-out of the whole selection (R23)

For each tuning group g:
1. Remove g.
2. Re-run **everything**: seeding (quantiles, tree cuts), grid, refinement, flat-region pick, combination, budget allocation.
3. Score the resulting set on g.

Pool across folds: detected events / total events, and false alarms / exposure hours.

- The headline is the pooled held-out result. In-sample numbers are reported as "screening" only.
- Report per-group results as well. One bad group is information, not noise.
- Pooled false alarms sum across programs in each fold, which is conservative.

**Admitted leaks.** Write down anything that touches all groups. For example: "grid ladders were chosen after looking at all tuning events". It's better to say so than to pretend.

### 3. False alarms with honest bounds (R26)

- **Unit:** the alarm group (alarms within the merge window count once).
- **Exposure:** recorded running time, minus staged events, marks and pauses.
- **Rate:** false alarm groups / exposure hours, per 100 h (or per the budget's unit).
- **Exact Poisson (Garwood) 95 % interval** for k events in exposure T:
  - lower = χ²(0.025; 2k) / (2T)
  - upper = χ²(0.975; 2k+2) / (2T)
  - With k = 0: upper ≈ 3.69 / T for a two-sided 95 % interval (≈ 3.0 / T one-sided). State which one you use.
- In the field ([10](10-field-verify.md)), add **label bounds**: lower = false only; upper = false + unsure + not seen.

Illustrative: 0 false alarms in 2 h gives a two-sided upper bound of about 1.8 per hour. A budget of 0.5/h can't be shown on 2 h of data. Say that rather than "0 FA".

### 4. Choosing finalists

From the leaderboard, choose at most 2–3 finalists **by the pre-registered rule**:
- LOGO detection at or under the budget's upper bound;
- simpler wins ties;
- every program earns its place (R22).

Write the finalist names into PREREG **before** the holdout.

### 5. The holdout, once (R25)

Holdout recordings were imported by the user into `holdout/` (chapter 04 §1b) and have never been in `data/`. Check that before trusting the result: no holdout group id may appear in the tuning store or any earlier run.


1. **Validate the scorer** on the baseline (the deployed or previous set) against expected behaviour, without looking at candidate results.
2. Get the user's go (R32).
3. Score the named finalists on the holdout group, **once**.
4. Record the result. **No retuning** after the look. If the result is bad, it goes into the next loop's thinking, not into this set.

PumpGuard, illustrative: holdout site opened once. Baseline 4/11 events, finalist 7/11, both with 2 false alarms (dead-heads during valve tests).

### 6. Run log entry (`research/RUN_LOG.md`)

```
### Run N: <date>, <data scope>, <mode>
Settings:      grid, seeds, budget, templates, warm start, code version, emulator ASSUMPTIONS hash
Data:          groups (tuning / testing), events per type, exposure hours
Run time:
Result:        LOGO events, LOGO FA/100h [95 % CI], per-group table; in-sample (screening)
Programs:      set name, hash, bytes, per-program contribution
Pre-registered rule: PR-n → kept / dropped / stopped
Deviations:
Trust:         what this number can and can't tell you (evidence tags)
Next:
Not made final unless the user says so.
```

## Gate

- The LOGO headline is in the run log with bounds.
- Finalists were named in PREREG before the holdout.
- The holdout was opened once, on the user's go, and its result recorded.

## Claude vs human

| Claude (validator) | Human |
|---|---|
| Runs LOGO, bounds, combination search; enforces PREREG; keeps the holdout sealed | Writes or approves the safeguards; gives the go for the holdout; chooses what to deploy |

## Pitfalls

- **In-sample 0 false alarms.** A retune removed 2 false alarms in-sample by fitting one 15-minute session. Leave-one-site-out showed the held-out site at 4 false alarms. The set was not deployed.
- **Free selection overfits.** Letting the combiner pick from everything gave the best in-sample numbers and the worst LOGO. Base set + 1–2 additions generalised better.
- **Scoring the holdout twice.** Not possible in fieldloop's workflow (the validator owns `holdout/` and needs the user's go), but it is the most common way projects fool themselves.
- **Budgets on tiny exposure.** With under 2 h of exposure, a 0.5/h budget means "zero false alarms allowed", so every pick was "silent on a small sample". Report the bound, and plan more exposure (stage 3).

## Rules

R10, R22, R23, R24, R25, R26, R32, R34.

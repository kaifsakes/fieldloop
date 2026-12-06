# 11. Iterate

**Skill:** `iterate` · **Owner:** loop-lead · **Output:** a decision `D<n>` with evidence, an updated tuning store, the next campaign plan

## Goal

Turn the field report into the next loop's plan: more data (and which), a retune, an architecture change, or stop. Then do it without breaking the comparability of the data you already have.

## Inputs

- The field report (stage 10).
- `research/RESEARCH_LOG.md` (stage 7), `research/RUN_LOG.md` (stage 8).
- The budget and success metric in `PROJECT.md`.

## The decision

Work through these questions in order. The first "yes" usually decides.

```
1. Device ≠ emulator anywhere unexplained?            → HALT, loop L3. Nothing else until fixed.
2. Data quality problem (gaps, labels, uncategorised)?  → fix capture/app/protocol (stages 2–5), re-collect.
3. Success metric met on testing groups, with bounds?  → plan a longer campaign to tighten the bound; shadow → rollout.
4. Misses concentrated in one class with < 12 events / < 3 groups?
                                                       → more data of that class (back to 3). Don't search on it yet.
5. False alarms dominated by one new confuser?          → add it as a named confuser + challenge block; hard negatives
                                                         into tuning store; retune (back to 7).
6. Every architecture converges on the same trade-off (R31)?
                                                       → stop searching; the limit is data. Say which data.
7. A structural limit of the target blocks a class?    → architecture change (e.g. host-orchestrated stages,
                                                         a different target); design-review first (loop L5).
8. A class the target can express, but not within the false-alarm budget?
                                                       → change the alarm POLICY, not the thresholds: a tiered
                                                         response (a quiet prompt first, escalation only if not
                                                         cancelled) or an info-only program with its own, looser
                                                         budget; design-review + user approval.
```

**Alarm policy is a design lever.** Some classes can only be caught by a loose program that fires far too often to be an alarm (PumpGuard's front-only program for self-clearing air locks, at ~90 false alarms per 100 running-hours, illustrative). Don't fight that with thresholds. Give the program a different **role**:
- **info:** logged and reported, no alert. It counts against its own budget, not the alarm budget.
- **tier 1 prompt:** the operator gets a quiet "is the pump dry?" with a cancel window; only an unanswered prompt escalates to tier 2 (stop the pump, notify).
- **shadow:** logged only, to collect the data that might one day separate the class (R29).

Record the roles in the release manifest, in device info and in the data format. Re-state the success metric per role in `PROJECT.md` (approved by the user).

Record the answer as `D<n>` in `docs/DECISIONS.md`:
- Decision.
- Why (with numbers and evidence tags).
- What it caught.
- Limits.
- Revisit if.

## Retune without breaking comparability

- **Build the tuning store** (`data/tuning/`, owned by the dashboard-engineer): staged data + field data from **tuning groups** only (events snapped onto the signal, hard negatives, exposure). Check for leakage. In the PumpGuard story, missed events were at first left out of the store, which made the retune look better than it was.
- **Warm-start** from the deployed set (R21).
- **Validate exactly as before** (R23–R26), with the deployed set as the baseline on the same data.
- **Don't change the deployed set mid-campaign** (R30). A retune that wins goes to shadow on the next campaign, not into today's devices.
- Deploy only if the gain is real **on held-out groups**, beyond the bounds. PumpGuard Run 11 (illustrative) won in-sample and lost on the held-out site, so it was not deployed. That outcome is a success of the process.

## Architecture changes

When a target limit blocks a whole class, consider splitting the work:
- **front programs** that detect the event;
- the host (MCU) **enabling tail programs** that check the aftermath from the right moment.

The cost is firmware complexity and timing slack. The same rules apply as for any change:
- design-review (L5);
- emulator support for the new semantics;
- device-vs-emulator on the first field session;
- slack for start latency.

PumpGuard, illustrative: host-started tails reproduced the baseline exactly and added 2 detections in validation. The first field check showed the tail timers start 2–4 ticks late, so windows got +8 ticks of slack. The set was kept in shadow until a full campaign confirmed it.

## Stop (R31)

Stopping the search is a result. Write:
- what converged, with the numbers;
- what the bottleneck is ("running hours from more sites", "≥ 12 self-clearing air locks from ≥ 3 sites");
- what would reopen it;
- the recommendation for the deployed set (often: keep the simple baseline).

## Feedback into the rules (loop L6)

Every surprise in this loop gets a `CORRECTION:` or lesson line in `docs/STATUS_LOG.md`. If it would bite again, it becomes a rule in `CLAUDE.md` §8, or a proposed change to `playbook/RULES.md` (upstream it if it's general).

## Gate

- `D<n>` recorded, with evidence.
- The tuning store updated and leakage-checked.
- The next campaign plan (or stop note) in STATUS, with the user's asks listed.

## Claude vs human

| Claude (loop-lead) | Human |
|---|---|
| Works through the decision questions, writes the decision, plans the next loop | Decides budget and priorities, approves, recruits more sites, runs the next campaign |

## Rules

R10, R21, R23, R24, R25, R26, R27, R30, R31, R34.

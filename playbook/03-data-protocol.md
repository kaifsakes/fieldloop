# 3. Data protocol

**Skill:** `data-protocol` · **Owners:** loop-lead (author), reviewer · **Outputs:** `docs/data/DATA_PROTOCOL.md`, `docs/data/FIELD_SESSION.md` (session sheet), the group roster with roles

## Goal

Decide what to record, from which groups, how much, and in what order, so the data can answer the question in `PROJECT.md`. Fix who is tuning data and who is testing data **before** the first recording (R10).

## Inputs

- `PROJECT.md`: the pattern, confusers, groups, exposure unit, budget.
- Capture limits from stage 2: take length, storage, battery, link.
- The physics note from stage 1.

## What to decide

### 1. Classes

| Kind | What | PumpGuard (illustrative) |
|---|---|---|
| **Positive types** | Each way the event happens. These become families in stage 7 | Fast suction loss, slow drawdown (tank emptying), air lock |
| **Confusers** | Things that look similar and must *not* alarm | Discharge valve closed (dead-head), normal stop, mains voltage sag, low-demand cycling |
| **Everyday exposure** | Ordinary operation; the denominator for false alarms | Normal running across demand levels and times of day |

### 2. Two campaigns

| Campaign | Purpose | Shape |
|---|---|---|
| **Phase 1, staged** | Learn the signature | Short, fixed-order takes per group: each positive type × N repetitions, each confuser × M, plus everyday blocks. A still lead-in and lead-out for each take |
| **Phase 2, field** | Measure in real life | Long, mostly unscripted sessions with the detector running on the device, live alarm labelling, a few staged events at random moments, challenge blocks of confusers |

### 3. Groups and roles (R10)

Write the roster before recording:

```
| Group  | Role    | Notes                         |
| site-A | tuning  | booster pump, 1.5 kW          |
| site-B | tuning  | borehole, 2.2 kW              |
| ...    |         |                               |
| site-G | testing |                               |
| site-H | testing |                               |
| site-I | holdout | sealed: nobody looks until R25 |
```

PumpGuard (illustrative): 6 tuning sites, 2 testing sites, 1 holdout site.

- Testing data never feeds tuning.
- The holdout is not even plotted until the validator opens it once ([08](08-validate.md)).

### 4. Amounts

Work backwards from the false-alarm budget. With zero false alarms observed, the **one-sided** 95 % upper bound on the rate is about 3.0 / exposure, so to *demonstrate* a rate ≤ λ you need about 3 / λ of exposure with no false alarms. (Reports use two-sided Garwood intervals, R26, whose upper limit at zero is about 3.69 / exposure. Say which one a number is.)

| Budget | Exposure needed to show it with 0 FA |
|---|---|
| 1 per 100 h | ~300 h |
| 1 per pump-week (~40 running hours) | ~120 running hours |
| 1 per day (24 h) | ~72 h |

You will usually not get there in one loop. Say so in the protocol, and plan the first loop as a **first estimate**. PumpGuard's first loop planned about 60 running hours of field data: enough to see a rate of a few per 100 h, not to prove the budget.

For positives: aim for at least 3 repetitions of each type per tuning group, and at least 12 events of a type from 3 or more groups before you trust a program built for that type.

### 5. Session design

**Phase 1 take sheet:** fixed order and fixed numbering (event 01–03 = type 1, …), so files can be checked against the plan. Leave a still lead-in and lead-out of a few seconds each.

**Phase 2 session sheet (`FIELD_SESSION.md`):**
- [ ] Session length (for example 30–60 min).
- [ ] Unscripted blocks and challenge blocks, marked in the app (R28).
- [ ] Staged events at random times; **vary the aftermath** (R28). PumpGuard: after a staged dry run, sometimes the pump trips, sometimes the inlet reopens, sometimes a technician cycles the valve. Always leaving it in a clean dry state would flatter detection.
- [ ] Every mark categorised (R13).
- [ ] Pauses marked, so they are excluded from exposure.
- [ ] **Alerts go to the operator only** (R38), unless the protocol deliberately tests the subject's response. A site worker who hears the alarm changes what happens next.
- [ ] Link loss is part of the plan: the operator keeps marking; marks carry their own time and are sent later ([02](02-capture-system.md) §2a). Note link losses on the sheet.
- [ ] End-of-session: the device copy is downloaded and verified, alarms are reconciled with the device log (it wins), and the export is shared.

**Pilot session.** Before the first campaign group, run one pilot (for example 30 min) with the full session sheet. Pass criteria, written before it:
- device = emulator on every alarm, which also **measures the match offset window** used later ([10](10-field-verify.md));
- battery or power use over the session, so real sessions don't die halfway;
- every mark categorised, the export imports cleanly, and the operator can follow the sheet unaided.

After the pilot, and **before** the first campaign group, fix the campaign's success criteria in `research/PREREG.md`. Changes after that are logged deviations (R24).

### 6. Metadata

Per group, keep: role, hardware revision, mounting or installation details, and anything that may matter for fairness (pump size, pipe type). **Never use these as detector inputs** unless the detector target can read them. Keep personal data out entirely, or anonymised and consented.

## Artifacts

```
docs/data/
  DATA_PROTOCOL.md    classes, campaigns, roster+roles, amounts, take order, analysis plan pointer
  FIELD_SESSION.md    the printable session sheet for operators
  roster.csv          group, role, metadata (no personal data)
```

The **analysis plan** for Phase 2 (alarm grouping, exposure rules, label bounds, CIs; see [10](10-field-verify.md)) is written here or in `research/PREREG.md`, **before** the first field session.

## Gate

The user approves `DATA_PROTOCOL.md` after a `design-review` round, and the roster with roles is committed before the first recording.

## Claude vs human

| Claude (loop-lead, reviewer) | Human |
|---|---|
| Drafts, does the exposure arithmetic, reviews adversarially | Decides the amounts they can afford, recruits sites or subjects, gets consent, records |

## Pitfalls

- **Takes shorter than the aftermath.** PumpGuard's first staged takes stopped 5 s after the event. The plateau signature needs more than 2 s *after* settling, so some takes ended before the signature finished. Make takes longer than the longest aftermath you might test.
- **Everyday data too thin.** Positives are fun to stage; exposure is boring to record. The first loop had 30 staged dry runs per site and only ~2.5 running hours per site. Every false-alarm number had a huge upper bound. Budget the boring hours first.
- **Aftermath always clean.** Early field sessions always left the pump cleanly dry after a staged event. Detection looked great, until real air locks cleared themselves. Vary the aftermath.
- **Roles decided after looking.** A site that "looked weird" was quietly moved from testing to tuning. That is selection. Rule R10: roles are fixed in the roster before data exists.

Side examples:
- Glass-break: groups are homes (different rooms, glass types). Confusers are dropped cutlery, a dog bark, a slammed door. Exposure is home-nights.
- Cold-chain: groups are containers. Positives are a degraded seal (staged with a shim). Confusers are door openings and defrost cycles. Exposure is container-days.

## Rules

R7, R10, R13, R24, R26, R28, R38.

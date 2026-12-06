# RESEARCH_LOG (excerpt)

> Fictional. Owner: pattern-researcher. Interpretation lives here; scores live in RUN_LOG and `research/runs/` (validator).

## RESUME HERE

Round 2 closed 2026-05-25 (R31). See Conclusion 2. Search resumes only under PREREG §STOP-2.

## Safeguards (pre-registered, from PREREG S1–S5)

1. leave-one-site-out is the headline.
2. Flat region.
3. Added programs must add detections from ≥ 2 sites; simpler wins ties.
4. Poisson upper bound on every FA rate.
5. Holdout used once.

## Ideas

Every idea has a physical reason, and a data request if one is needed.

### Idea 1: current drop (2026-04-22)
- **Physics:** without water the impeller unloads, so the motor draws less current.
- **Result:** separates dry-run from *running*, but not from normal stop, mains sag or dead-head. All three also drop current. **Superseded by Idea 3.**

### Idea 2: pressure collapse first (2026-04-23)
- **Physics:** suction loss collapses discharge pressure within seconds.
- **Result:** good for fast suction loss (family "pressure-first"). Slow drawdown and air lock sag current *before* pressure gives way, so that family is "current-first". **Two families, one program each.**

### Idea 3: the aftermath plateau (2026-04-26)
- **Physics:** a dry pump still spins and churns air and vapour. Current settles on a **low, flat plateau at about 40–60 % of running**, while pressure stays collapsed.
  - A normal stop goes to ~0 A.
  - A dead-head keeps pressure **high**.
  - A mains sag recovers within a second.
- **Data request** (dashboard-engineer, 04-26): current and pressure 0–8 s after each event and confuser, aligned on the confirmed collapse. Median and IQR by class.
- **Result:** the clearest separation in the dataset. Batch 3 → B0 (Run 5).

### Idea 4: air lock via power factor (2026-04-30)
- **Physics:** air in the suction line makes the load intermittent. PF drops and I_rms ripples before the plateau forms.
- **Result:** batch 4 → F2 (Run 6), +5 air locks from 3 sites.

### Idea 5: soft drawdown (class W) (2026-05-20)
- **Physics:** a slow drawdown can leave enough water for pressure to hover just above the collapse threshold for minutes.
- **Result:** every version that catches it also fires on low-demand cycling (+2–3 FA per 100 h for +2 detections). **Not deployable. Shadow candidate (D7).**

## Leaderboard

| Rank | Set | leave-one-site-out detections | LOGO FA per 100 h (95 % UB) | In-sample (screening) | Bytes | Run |
|---|---|---|---|---|---|---|
| 1 | F2 (= `pg_set_v1`) | 44/48 | 3.9 (8.9) | 46/48, 1 FA | 300 | 6 |
| 2 | B0 | 39/48 | 3.1 (7.8) | 42/48, 1 FA | 196 | 5 |
| — | Run 4 free selection | 35/48 | 3.1 (7.8) | **44/48, 0 FA** | 488 | 4 |
| 3 | A0 | 33/48 | 2.3 (6.7) | 38/48, 1 FA | 172 | 3 |

The Run 4 row is kept on purpose: it's the best in-sample number in the project and among the worst held out.

## Tried and failed (don't repeat)

| Idea | Why it failed | Run |
|---|---|---|
| Current drop alone | Normal stop, mains sag and dead-head share it | 3 |
| Longer plateau hold (≥ 6 s) | Technicians stop the pump at 5–8 s in 3 of 14 field events; zero gain in-sample | 7 |
| "Pressure low at any time in the next 10 s" | A single-shot stage resets on the first failed tick (OQ-6); it never waits | 7 |
| Combined "current flat AND pressure flat" in one stage | The chip resets per channel (OQ-12). Rebuilt as two resets | Field 1 |
| Tail windows with 1 tick of slack | The chip starts tails 2–4 ticks late; use +8 | Field 1 |

## Conclusion 2 (2026-05-25): stop searching

Batches 5–7 tried three layouts:
- parallel programs;
- one long chained program;
- a front plus MCU-enabled tails.

All of them land on **+4 to 8 dry-runs for +1 to 3 false alarms per 100 running-h** over F2. That's the signature of fitting noise (R31). The limits are:
1. **Class W examples:** 4 soft drawdowns in total, from 2 sites.
2. **Low-demand running-hours:** 38 h in total, which is where most false alarms come from.

**Recommendation:** release `pg_set_v2` (fixes only), run the soft-drawdown program as a **shadow** on every unit, and add 4 low-demand sites before searching again.

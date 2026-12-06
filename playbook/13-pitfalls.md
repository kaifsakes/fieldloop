# 13. Pitfalls

A catalogue of failure patterns. Each one is described generically, then as a fictional story (mostly PumpGuard; all numbers illustrative), then by the rule it produced. They recur across domains. If you recognise your project in one, read the rule.

## Hardware and target

| # | Pitfall | Symptom | Cause | How it was caught | Rule |
|---|---|---|---|---|---|
| P1 | **Feature the target can't compute** | A great separator in the notebook; no way to express it on the device | Searched before reading the target's limits | Design review of the export | R1, R2 |
| P2 | **Unit factor error** | Thresholds wrong by a constant (×1000, ×4096, counts vs volts) but "working" in simulation | Engineering units vs register units | Showing the stored value next to every threshold | R2 |
| P3 | **Nominal clock** | Timers about 3 % long; windows miss by a few ticks | Datasheet 50 Hz vs measured 48.7 Hz | Counting samples against the MCU clock | R3 |
| P4 | **Undocumented semantics** | Emulator-only alarms on events sitting exactly on a threshold step | Emulator assumed `≥`, chip uses `>` | Device-vs-emulator matching | R5, R27 |
| P5 | **Bank/page boundary** | "Load failed: read-back mismatch" after OTA | Writes past the 256-byte bank wrapped instead of carrying | Device read-back | R16, R5 (boundary behaviour is an assumption until the device confirms it) |
| P6 | **Combined-channel condition** | A "both flat" state passes in the emulator, never on the chip | Ambiguous multi-channel mask semantics | Field match: stage never reached on the chip | R5 |
| P7 | **Start latency** | Single-shot windows with 1 tick of slack fail on the device | Tail timers start 2–4 ticks late | First field check of host-started tails | R5, R14 |
| P8 | **Touching running detector memory** | Phantom alarms from programs that weren't loaded | Debug build read program memory while the detector ran | Alarms impossible for the loaded set | R37 |

## Data and labels

| # | Pitfall | Symptom | Cause | How it was caught | Rule |
|---|---|---|---|---|---|
| P9 | **Streaming ≠ logging** | Live view perfect; device copy missing 4 % under load | Storage stalls under radio load | Device copy vs app copy check | R7, R34 (PASS needs the device copy decoded) |
| P10 | **Identity by filename** | Duplicate recordings, double-counted coverage | Exports renamed by a chat app | Content hash | R6 |
| P11 | **Bridged gaps** | A reviewer sees a "plateau" that is a straight line across a gap | Plot interpolation | Gaps drawn as gaps | R7 |
| P12 | **Label on the rebound** | Some timelines shifted by 1–2 s | Snapping rule v1 chose the largest change, which was the rebound | Overlays showed a second cluster | R12 |
| P13 | **Late button press** | A staged event labelled in the middle of its own aftermath | Operator pressed "done" ~20 s late | Snapping searches after "start" | R12 |
| P14 | **Uncategorised marks** | Marks counted neither as events nor exposure | App allowed a mark without a category | Field report listed unusable marks | R13 |
| P15 | **Aftermath always clean** | Great staged detection; real events missed | Staged events always left in the ideal state | Real self-clearing events in the field | R28 |
| P16 | **Too little exposure** | Every false-alarm rate has a huge upper bound; budgets mean "zero allowed" | Positives recorded generously, exposure sparingly | Bounds reported with every rate | R26 |
| P17 | **Synthetic results quoted** | A tool "detects 96 %" on generated data | Synthetic store mixed into results | Separate stores, labels on reports | R9 |

## Search and validation

| # | Pitfall | Symptom | Cause | How it was caught | Rule |
|---|---|---|---|---|---|
| P18 | **The obvious feature** | Detection high, false alarms enormous | The event's onset is shared with confusers; the aftermath isn't | Overlays vs confusers; tree's first split | R18, R19 (look at the aftermath, not only the onset) |
| P19 | **Retracted claim** | "Pressure never drops below 30 % in normal running" | Quoted the highest per-site minimum | Re-check on all sites | R34 |
| P20 | **In-sample leaderboard** | 0 FA in-sample; about 3 per 100 h held out | Fitting the tuning data | Leave-one-group-out | R23 |
| P21 | **Lost known-good point** | A new run picks something worse than the last | Seeded grid moved; old winner fell off it | Comparing with the previous run | R21 |
| P22 | **Grid explosion** | 100× points, 20× time, worse held out | Crossing axes around warm points | Run time and LOGO | R20, R21 |
| P23 | **Fitted vs round threshold** | Fitted band loses on new sites to a round one | Fitting noise | LOGO comparison | R20 |
| P24 | **Single-group component** | An added program helps one site; its false alarms show up on others | Fit to one group's quirks | ≥ 2 groups rule | R22 |
| P25 | **Post-hoc rule change** | "Let's drop that family, it looks noisy" after seeing results | Selection after the look | Pre-registration and deviation log | R24 |
| P26 | **Holdout peeking** | Holdout result improves across "small fixes" | Retuning after the look | The validator owns the holdout; user's go; once | R25 |
| P27 | **Leaky tuning store** | A retune looks better than it is | Missed events left out of the tuning store | Leakage check before retune | R10 |
| P28 | **Searching past the limit** | Every architecture lands at +3–6 events for +2–4 FA/100h | The limit is data | Convergence across architectures | R31 |

## Deployment and field

| # | Pitfall | Symptom | Cause | How it was caught | Rule |
|---|---|---|---|---|---|
| P29 | **Silent threshold change** | Field alarms match no known set | Hand-edited header | Unknown hash refused in analysis | R17 |
| P30 | **Mid-campaign swap** | Two halves of a campaign can't be compared | Retune deployed during the campaign | Campaign plan review | R30 |
| P31 | **"Probably noise"** | Nearly dismissed an emulator-only alarm | Pressure to keep going | L3: a mismatch halts | R27 |
| P32 | **Confuser in the wrong block** | Unscripted false-alarm rate inflated | Confuser test run in an unscripted block | Block marks in the app | R28 |
| P33 | **Tuning sites in the headline** | Headline too optimistic | Pooled all sites | Roles in the roster | R10 |

## Team and process

| # | Pitfall | Symptom | Cause | How it was caught | Rule |
|---|---|---|---|---|---|
| P34 | **Premature PASS** | A gate declared passed, then retracted | Evidence from the wrong copy (app view, not device) | Device copy decode | R34 |
| P35 | **Flash during a live session** | A recording interrupted | "Flash when ready" approved too early | The operator noticed | R32 |
| P36 | **Destructive install** | Stored recordings wiped by an install command | A tool's default uninstalls first | Lost data | R32 (+ `CLAUDE.md` §8 forbidden command) |
| P37 | **Stale STATUS** | New sessions resume from the wrong state | STATUS not rewritten; history not moved | A new session's first action was wrong | R35 |
| P38 | **Role drift** | Nobody owns routing; or a worker leads without anyone saying so | Roles not written down | Confusion about who decides | R32, R36; routing is a named loop-lead duty, and a change of lead is a decision |
| P39 | **Copied facts** | One update needs 5 files; they drift | Restating instead of linking | Contradictions between docs | R33, single sources |
| P40 | **Context runs out mid-change** | Half-applied edits; lost reasoning | No checkpoint before a long task | The next session can't resume | R35 |
| P41 | **Silent rule deviation** | A set swapped mid-campaign, a bench check skipped, a set live without shadow; nobody wrote it down | The user asked for speed and the agent complied quietly | Field analysis mixes two detector hashes | Waiver: `D<n> WAIVER R<n>` with scope, risk and what is lost; analysis split by hash (`RULES.md` preamble) |
| P42 | **Cued subject** | Field aftermaths look unnatural; detection looks better than in production | The person or site being measured heard the alarm and reacted | Operator notes; replay shows behaviour change right after alarms | R38 |

## Side examples, to show the patterns travel

- **Glass-break (audio, int8 model):**
  - P2: a log-mel front-end computed in float on the PC and in Q15 on the MCU disagreed on quiet clips, until the emulator compiled the same C.
  - P15: every staged break happened in a quiet room. In real homes the TV was on.
- **Cold-chain (cloud rules):**
  - P3: uplink timestamps came from the gateway, not the sensor, so "door open > 10 min" was off by the uplink interval.
  - P28: every rule variant converged once defrost cycles were labelled, and the limit became the number of containers with real seal failures.

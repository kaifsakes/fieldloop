# Field session sheet

**Session id:** ______ · **Group:** ______ (role: tuning / testing) · **Operator:** ______ · **Date/time:** ______
**Device:** ______ · **Firmware:** ______ · **Detector set + sha8:** ______ (must match STATUS)

## Before
- [ ] Device info shows the expected set hash and load state OK
- [ ] Storage has room; battery ≥ ___ %; clock correct
- [ ] App shows live data; the right group selected
- [ ] Alarms go to the operator only (the person being measured is not alerted, R38)
- [ ] First session of a campaign? It is the **pilot**: follow the pilot pass criteria in DATA_PROTOCOL

## Blocks
| # | Type (unscripted / challenge) | Start | End | Planned staged events / confusers | Notes |
|---|---|---|---|---|---|

## During
- Label every alarm (real / false / unsure) as soon as safe.
- Missed event? Press **Mark → Missed** and pick the category and "how long ago".
- Staged event? Press **Mark → Staged** *before* staging; vary what happens after (see DATA_PROTOCOL §2).
- Pauses (device unplugged / machine off) → **Pause** mark.

## After
- [ ] Stop · verify against device copy · export · send
- [ ] Note anything unusual: ______

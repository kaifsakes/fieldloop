# Release: <set name> v<version>

| Field | Value |
|---|---|
| SHA-256 | <full> (sha8 <…>) |
| Formats | <.h / .json / .bin / blob / register script> |
| Programs and roles | <P1 alarm · P2 alarm · P3 info · P4 shadow …> |
| Resources | <bytes / programs / timers> of <limits> |
| Max latency | <samples> = <s> at measured rate |
| Acquisition config required | <must match CONSTRAINTS §1> |
| Export gate | round-trip ✅ · emulator = surrogate on <n> recordings ✅ · resources ✅ · boundary encodings ✅ |

## Validation (with evidence tags)
| Metric | Value | Evidence |
|---|---|---|
| Held-out detections (leave-one-group-out) | | [SIM] run <n> |
| Held-out FA/h (95 % CI) | | [SIM] run <n> |
| Holdout (opened once) | | [SIM] run <n> |
| Device = emulator on bench | | [VERIFIED-HW] session <id> |

## Changes from previous release
<…>

## Deployment
- Delivery: <compiled-in + firmware OTA / runtime blob>
- Shadow plan: <which programs run log-only, where, how long>
- Rollout: shadow → <n> devices → all · Rollback: <how>
- Approved by the user: <date> (D<n>)

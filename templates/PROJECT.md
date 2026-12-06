# PROJECT: <project name>

**Status:** DRAFT · approved by the user on: <date> (decision D1)
**Owner of this file:** loop-lead. Single source for *what* we're building; link here instead of restating.

## 1. Goal
- **Pattern / event to detect:** <plain words>
- **Why it matters:** <consequence of a miss; of a false alarm>
- **What happens on detection:** <alert / log / actuation / prompt-then-escalate>
- **Latency requirement:** detect within <N> s of <anchor>

## 2. Success metric
| Metric | Target | Unit of exposure |
|---|---|---|
| Detection (held-out groups) | ≥ <x> % | per event |
| False alarms | ≤ <y> | per <hour / device-day / machine-week> |
| Detection window | [anchor − <pre> s, anchor + <post> s] | |
| Alarm merge window | <s> s (alarms closer than this = one alarm group) | |

## 3. System
| Part | Model / version | Role | Datasheet |
|---|---|---|---|
| Sensor(s) | | | `docs/hardware/datasheets/…` |
| Detector target | <on-sensor engine / MCU fixed-point / DSP / int8 NN / gateway / cloud> | runs the detector | |
| Controller | | logging, link, OTA | |
| Link | <BLE / Wi-Fi / LoRa / cellular / USB / SD> | | |
| Storage on device | | source of truth | |
| Capture app | <Android / iOS / desktop / web> | labels, export | |
| Analysis | <dashboard stack> | | |

## 4. Data
- **Groups (holdout unit):** <subject / site / machine / home / container>; planned count: <n>
- **Positive event types:** <list>
- **Confusers:** <list>
- **Staged vs observed:** <which can be staged safely>
- **Existing data formats to keep:** <or "design one">

## 5. Human gates (who does what)
| Action | Who | How |
|---|---|---|
| Record / stage events | <names or roles> | |
| Flash / install | the user | agents hand the exact command |
| Approve designs, releases | the user | |
| Open the holdout | the user | `.fieldloop/holdout_open` |

## 6. Constraints
Ethics/consent: <…> · Privacy: <…> · Safety: <…> · Timeline: <…> · Budget: <…>

## 7. Undecided
- <item> (owner, by when)

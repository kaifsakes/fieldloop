# Integration guide: <set name> v<version> on <integrator hardware>

**Evidence tags:** [VERIFIED-HW] seen on our device · [DOC] datasheet · [TUNED] from search · [ASSUMPTION] not yet verified on yours.
**Package:** `releases/<set>/` (sha8 <…>) · **Contact:** <role/person>

## 1. Requirements that must match
| Item | Required value | Why | Tag |
|---|---|---|---|
| Acquisition config (rate, range, filters) | | thresholds assume it (R4) | |
| Detector engine version / part | | | |
| Mounting / wiring / orientation | | | |

## 2. Init sequence (exact order)
1. 
## 3. Load, read back, enable
## 4. Alarm / interrupt handling
<status read, debounce, what to report, latency budget>
## 5. After a sensor reset or brown-out
<reload + read-back + re-enable; report the event>
## 6. Never do while the detector runs
<e.g. read or write program memory (R37)>
## 7. Measure the sample rate on your unit
<method; what to do if it differs by more than <x> %>
## 8. Porting notes
## 9. Bench procedure with expected output
| Step | Do | Expect | Tag |
|---|---|---|---|
## 10. Known pitfalls
## 11. Versioning
Never change thresholds silently: each set has a name, version and hash, reported in device info and in every alarm.

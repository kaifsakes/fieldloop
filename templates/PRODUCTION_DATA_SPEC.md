# Production data spec: keeping the loop running on a fleet

**For:** <integrator> · **Set:** <name, sha8> · **Owner:** loop-lead
Collect exactly this, and nothing else, so detectors can be re-validated and retuned on real-world data.

## 1. Alarm record (one per alarm, live or shadow)
| Field | Type | Example |
|---|---|---|
| alarm_id | uint, increasing per device | |
| device_time_utc | timestamp | |
| sample_index | uint32 at status read | |
| program_mask | bit per program | |
| program_role | alarm / info / shadow | |
| set_hash | first 8 bytes of SHA-256 | |

## 2. Outcome (one per alarm)
<cancelled / confirmed / timeout + response time>

## 3. Raw snippet (per alarm and per "missed" report)
Window: <pre> s before to <post> s after (missed reports: <n> s before). Raw samples exactly as read, sample indices, gaps marked never filled. Size ≈ <…> KB.

## 4. "Missed event" report
<time, how long ago, category>

## 5. Exposure counter
<per device per day: active minutes per set hash>, needed for false alarms per unit of exposure.

## 6. Metadata (on change)
<hardware rev, firmware, set name + full hash, measured sample rate, config, anonymous device/user id, optional consented attributes>

## 7. Do not collect
<continuous raw streams, location, names, unrelated sensors, …>

## 8. Keep the device fast
Detection never waits on logging; a rolling buffer; background writes; upload when idle; storage cap; rate limits.

## 9. Shadow programs and staged rollout
<slots reserved; log-only; compare against live on the same events; shadow → some → all; remote rollback>

## 10. Set updates
<compiled-in + firmware OTA, or a runtime blob: verify hash, inactive slot, activate only when idle, fall back on failure>

## 11. Consent, privacy, retention

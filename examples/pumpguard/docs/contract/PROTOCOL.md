# PROTOCOL: PumpGuard device ↔ app (excerpt)

> Fictional. **Canonical.** firmware-engineer writes this file; rows are agreed with app-engineer and approved by the user (L4).
> Golden vectors: `vectors/protocol.txt`. The app generates them; the firmware's real parser byte-matches them in host tests.

## Revision table

| Rev | Change | Why (evidence) |
|---|---|---|
| 1 | Commands START, STOP, GET_INFO; STATE notify; STREAM notify (raw metering words) | Initial |
| 2 | STREAM frame carries 8 samples per notify | Bench: 1 sample per notify capped at 31 Hz on the test phone |
| 3 | ACK with echo of the command `seq` | App resent START after a slow ACK; device started twice (bench session 3) |
| 4 | STREAM frame gets `seq_start` (u32, index of the first sample) | Reconnect lost 40 frames; the app couldn't place the next batch (bench session 6) |
| 5 | VERIFY_RANGE / READ_RANGE for gap fill from the SD copy | Bench rec 5: 212 samples missing on the phone around a reconnect; "looked complete" (STATUS_LOG CORRECTION 03-19) |
| 6 | GET_INFO adds `rate_mhz_measured` (u32) | QA: measured 48.7 Hz vs nominal 50 on every unit (R3) |
| 7 | SEQ_ALARM notify: `{sample_idx u32, prog_mask u8, set_hash8 [8]}` | Every alarm must carry the set that produced it (R17) |
| 8 | MARK requires `category` (u8, 0 = invalid, rejected with ERR_CATEGORY) | Site 2: 5 uncategorised marks, unusable (R13) |
| 9 | GET_INFO adds `load_state` (IDLE / VERIFIED / MISMATCH, as a 3-char code) | Bench load of a 300 B set read back wrong (OQ-9) |

## SEQ_ALARM (rev 7)

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | `0x51` message type |
| 1 | 4 | `sample_idx`, little-endian, index of the tick the status was read |
| 5 | 1 | `prog_mask`, bit n = program n fired |
| 6 | 8 | `set_hash8`, first 8 bytes of the active set's SHA-256 |

## MARK (rev 8)

| Offset | Size | Field |
|---|---|---|
| 0 | 1 | `0x30` |
| 1 | 4 | `sample_idx` at the press |
| 5 | 1 | `category`: 1 fast suction loss, 2 slow drawdown, 3 air lock, 10 dead-head, 11 normal stop, 12 mains sag, 13 low-demand cycling, 20 missed dry-run. **0 is rejected** |
| 6 | 1 | `offset_s`: how long ago (for "missed dry-run"; 0 otherwise) |

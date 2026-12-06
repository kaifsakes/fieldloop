# PROTOCOL: bytes between device and app

**Owner:** firmware-engineer writes; rows agreed with app-engineer; approved by the user (loop L4).
**Canonical copy:** this file only. Other repos/folders link here. Golden vectors: `vectors/protocol.txt`.

## Revisions
| Rev | Change | Why (cite the evidence: session, recording, bug) | Vectors updated |
|---|---|---|---|
| 1 | Initial | design rev N approved (D<n>) | yes |

## 1. Transport
<BLE GATT services/characteristics, MTU, connection params · or serial framing · or MQTT topics · or LoRa ports>

## 2. Framing
<header, sequence numbers, length, CRC, endianness>

## 3. Commands (app → device)
| Code | Name | Payload | Allowed in states | Reply | Errors |
|---|---|---|---|---|---|

## 4. Events (device → app)
| Code | Name | Payload | When |
|---|---|---|---|

## 5. Stream
<sample frame layout, batching, sequence counters, how gaps are detected>

## 6. Device-copy access
<list / verify (per-block CRC) / read range / download (resumable) / delete / format: arm + execute token>

## 7. OTA
<begin / data / verify hash / swap / confirm / rollback; idle-only; pacing; resume>

## 8. Device info
<firmware version, acquisition config, measured rate, detector set name + hash, program roles (alarm / info / shadow), load state, storage, battery>

## 9. Alarms and link loss
- Alarm ids are per session and increasing. The device keeps a ring of the last <n> alarms; the app pages through it after reconnecting (GET_ALARMS from id).
- Storm limit: at most <n> alarm events per second; beyond that, a per-second summary event.
- Reconciliation: the device log wins. The app marks alarms it saw live vs replayed (late).
- Marks sent while disconnected carry an index estimated from the measured rate and a mark_id; the device dedupes by mark_id.
- The app reconnects for as long as the recording continues; the journal is replayed after an app restart.
- Operator-only alerts: the person being measured is not alerted unless the protocol says so (R38).

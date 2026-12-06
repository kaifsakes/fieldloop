# EMULATOR_SPEC: exact semantics to implement

**Owner:** hardware-researcher (writes), emulator-engineer (implements). Bit-exact means: same artifact in, same triggers out, same sample index.

## 1. Artifact format
<encoding tables: opcodes / register map / blob layout / model tensor layout; endianness; alignment>

## 2. Execution semantics
| Behaviour | Spec | Source / assumption |
|---|---|---|
| Comparison operators | `>` vs `≥` per condition | |
| Reset / restart | | |
| Timer start and expiry | | |
| Overflow / saturation | | |
| Memory paging / bank boundaries | | |
| Multiple programs: order, shared state | | |
| Output / interrupt generation | | |
| Host-side scheduling (MCU starts/stops programs) | fresh start on enable; start lag as a measured range | |

## 3. Vendor worked examples (must reproduce byte-for-byte)
| ID | Source (doc, page) | Input | Expected artifact bytes / output |
|---|---|---|---|

## 4. Assumptions (A-n)
| ID | Behaviour assumed | Why | Status (UNCONFIRMED / CONFIRMED / CHANGED) | Evidence |
|---|---|---|---|---|

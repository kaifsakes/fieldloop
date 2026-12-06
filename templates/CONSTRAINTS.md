# CONSTRAINTS: what the detector target can compute

**Owner:** hardware-researcher. Every row cites a document and page. A feature not in this file does not exist (R1, R2).

## 1. Acquisition configuration (frozen, R4)
| Setting | Value | Source |
|---|---|---|
| Sample rate (nominal) | | |
| Sample rate (measured, how) | | bench: <method> |
| Range / full scale | | |
| Filters / gains | | |
| What the log records vs what the detector sees | must be the same node, or documented | |

## 2. Signals available to the detector
| Signal | Definition | Units as evaluated | Source |
|---|---|---|---|

## 3. Number format
| Where | Format | Step at typical values | Rounding / saturation | Source |
|---|---|---|---|---|

## 4. Time base
- Timers count: <samples / ticks>; max count: <n>; start latency: <known / A-n>
- Convert to seconds with the **measured** rate.

## 5. Resources
| Resource | Limit | Notes (banks, pages, alignment) | Source |
|---|---|---|---|

## 6. Operations
| Allowed | Forbidden |
|---|---|
| | e.g. averaging, filtering, cross-channel comparison, arithmetic between signals |

## 7. Safety rules for the running detector
- Reading/writing program memory while running: <safe / unsafe>; (R37)

## 8. Threshold display rule
Every threshold is shown as: engineering value · stored value (hex/int) · step size.

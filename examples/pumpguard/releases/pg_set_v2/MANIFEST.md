# Release manifest: `pg_set_v2` (fictional)

| Field | Value |
|---|---|
| Set | `pg_set_v2` |
| Supersedes | `pg_set_v1` (`3fa91c0e7d22b845`) |
| SHA-256 | `b74e02d19c6a5f38…` (sha8 `b74e02d19c6a5f38`) |
| Programs | 4: P1 pressure-first, P2 current-first, P3 air lock (**alarm**); P4 soft drawdown (**shadow**, log-only, R29) |
| Size | 388 B. Crosses the 256 B bank boundary; `BANK_SEL` written at 0x100 (OQ-9) |
| Target config | PMX-40, metering 50 Hz nominal / 48.7 Hz measured, `AUX_CFG` gain 2 (frozen, R4) |
| Max latency | 412 ticks (8.5 s at 48.7 Hz) |
| Built by | emulator-engineer, exporter `d9e1b40` |
| Approved by | the user, 2026-05-27 |

## Changes from v1

| Change | Why |
|---|---|
| Flat stage rebuilt as two per-channel resets (I_rms, AUX) | OQ-12 [VERIFIED-HW]: combined condition never passed on the chip |
| +8 ticks of slack on every tail window | Tails start 2–4 ticks late on the chip [VERIFIED-HW] |
| P4 soft-drawdown program, shadow only | Collect class W examples without alarming (D7) |

## Verification gate (R16), all must pass

| Check | Result |
|---|---|
| `decode(encode(set)) == set` | ✅ |
| Emulator == fast evaluator on every recording (tuning, testing, holdout, campaign 1) | ✅ 0 differences |
| Resources: ≤ 8 programs, ≤ 6 states, ≤ 3 thresholds, ≤ 2 timers, ≤ 512 B | ✅ |
| Register sequence writes `BANK_SEL` before 0x100 | ✅ |
| Emulator assumptions used are all CONFIRMED (compare `>`, per-channel reset, no bank auto-increment) | ✅ |

## Validation (emulator, illustrative)

| Data | Detections | FA per 100 running-h (95 % UB) | Note |
|---|---|---|---|
| Tuning, leave-one-site-out | 45/48 | 3.1 (7.8) | +1 vs v1 from the flat fix |
| Campaign 1 replay (testing) | 11/14 | 1.4 (4.2) | Replay of S7/S8 through v2 (testing, not tuned on) |
| Holdout S9 | — | — | Sealed; already used once for v1 |

## Files

| File | Use |
|---|---|
| `pg_set_v2.json` | Name, version, hash, programs, register-write table, metrics, assumptions |
| `pg_set_v2.h` | Compiled into firmware 1.4.0 |
| `pg_set_v2.bin` | Raw program images |

## Rollout (R29)

1. Bench unit: read-back OK, `load_state = VERIFIED`, device info shows `b74e02d19c6a5f38`.
2. 2 tuning sites for 1 week.
3. All units, **between campaigns** (R30).

Rollback: the previous slot keeps `pg_set_v1`. The app can revert remotely.

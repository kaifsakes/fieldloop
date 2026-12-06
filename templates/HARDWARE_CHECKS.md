# HARDWARE_CHECKS: the boundary of what has run on silicon

Everything not marked VERIFIED-HW here has **never run on the device**.

| Area | How to verify | Status | Evidence (recording id, counts, date) | Confidence |
|---|---|---|---|---|
| Measured sample rate | count samples vs reference clock over ≥ 10 min | | | |
| Device copy = app copy | bench recording with a link drop, verify + fill | | | |
| OTA + rollback | update, then force a failed trial boot | | | |
| Detector load read-back | load set, read back all bytes | | | |
| Device = emulator | bench session with the vendor example / first set | | | |
| Long soak | ≥ 60 min recording, streaming and logging; 0 sequence gaps on the device copy | | | |
| Power / battery | current or battery drop per hour in each state; sleep and wake | | | |
| Reload after sensor reset | force a sensor reset during detector mode; reload, read-back, re-enable event logged | | | |
| Alarm replay and storm | link drop during alarms; replay complete; storm summary appears | | | |
| Stall / detector-off spans | stop the data drain or the detector; the span is logged and excluded | | | |
| Back-to-back starts | several START/STOP cycles from reset; state and detector correct each time | | | |
| Bench-rig artefacts | debugger attached/detached, USB replug: do they reset the board? | | | |

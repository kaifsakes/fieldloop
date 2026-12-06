# DATA_FORMAT: files on disk

**Owners:** firmware-engineer (device file), app-engineer (export), dashboard-engineer (reader). Changes go through loop L4.

## 1. Device log file
- **Header:** magic, format version, device id, firmware version, acquisition config, **measured rate**, detector set name + hash, start time, sensitivities (raw → physical).
- **Pages:** fixed size; sequence counter of the first sample; samples (raw integers); CRC.
- **Events:** code, sample index, args. Covers:
  - start, stop, mark (with mark_id);
  - alarm (alarm_id, program mask, outputs);
  - fault;
  - **detector state**: stopped / running / reloaded / load-failed / storm, with the enable index;
  - storm summary (alarms per second while rate-limited).
- **Forward compatibility:**
  - event codes are append-only, never reused;
  - readers decode unknown codes as `UNKNOWN_<n>` and keep going;
  - the writer, every reader and the golden vectors change in one commit.
- **Close:** totals, clean-close flag. A file without it is "unclosed", decodable up to the last good page.

## 2. App export
- One file per recording: header block (`key,value` lines: format, device, firmware, set hash, label, template, group, start, measured rate, sensitivities, verify state) then rows `index, <raw channels…>`. **Missing samples have no row.**
- `<stem>.labels.csv`: kind (alarm / mark / staged / block / pause / activity), alarm_id or mark_id, sample_index (for marks sent during link loss: estimated from the measured rate, flagged), category, label (real / false / unsure / late_detection), group_id, notes.
- `<stem>.journal.jsonl`: every label action with wall time.
- `manifest.csv`: file, label, template, group, start, duration, samples, verify state, sha256.
- Layout: `<group>/<template>/<file>` zipped.

## 3. Units
| Channel | Raw type | Sensitivity | Physical unit |
|---|---|---|---|

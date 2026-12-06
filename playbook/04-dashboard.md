# 4. Dashboard: ingest, store, QA, viewer

**Skill:** `dashboard` · **Owner:** dashboard-engineer · **Outputs:** `dashboard/` (ingest, store, QA, viewer, daily report)

## Goal

Every recording is imported once, identified by its content, checked, and viewable, with no silent changes to the data. The dashboard is the lab bench for stages 5–10, so build it to last.

## Inputs

- `docs/contract/DATA_FORMAT.md`: exports, labels files, manifests, device log format.
- The user's first real export. Build against real data as early as possible; synthetic data is for tests only (R9).

## What to build

### 1. Ingest

```
export (zip / folder / single file)
  └─► hash the file (SHA-256) ──► already imported? skip
  └─► copy the original, untouched, to imports/<sha16>/ with sha256.txt   (R6)
  └─► unpack; read manifest; check it against the files (counts, durations, verified flags)
  └─► parse each recording ──► content hash of the sample block = recording ID   (R6)
          └─► duplicate content? link, don't re-store
  └─► store samples (columnar file per recording) + a catalogue row
  └─► attach labels / journal / device log (matched by session ID)
  └─► run event proposals (stage 5) and QA
```

- The recording ID is the hash of the **samples**, not of the file name. Files get renamed by chat apps and email.
- Group, type and label come from the manifest or folder layout. Allow corrections in the UI, but log every correction.
- A recording recovered from the device copy *replaces* the gappy phone copy, and the link between them is kept.

### 1b. Holdout recordings never enter the working store
Exports from groups whose roster role is `holdout` are routed by the importer to `holdout/<group>/`, never to `data/`. They don't appear in the viewer, the QA catalogue, coverage or the daily report; the dashboard shows only their counts and hashes. Agents can't write to `holdout/` (the human-gate hook blocks it), so the **user runs the holdout import command** the dashboard-engineer provides, for example `python -m dashboard.import --holdout <zip>`. The validator reads `holdout/` once, on the user's go (stage 8).

### 2. Store

| Table | Key fields |
|---|---|
| `imports` | import ID, sha256, filename, kind, counts |
| `recordings` | recording ID (content hash), group, label, type, session ID, device, firmware, detector hash, start, duration, measured rate, gap stats, verified flag, parent recording |
| `qa` | recording ID, checks JSON, QA version |
| `events` | recording ID, event name, proposed index, confirmed index, status, rule version, who, when |
| `labels` | field-session items: alarm, mark, staged, block, pause, with label and category |
| `groups` | group ID, role, metadata (never detector input) |

- Store samples **raw** (sensor counts) plus converted columns; never resampled (R7).
- Keep a plain CSV export of the catalogue, so the library can be rebuilt without the database.
- Keep the synthetic store **physically separate** (R9).

### 3. QA check registry

Each check is a function `(recording, samples) → pass | warn | fail, detail`. Results are cached, keyed by the QA version, so they re-run when the checks change.

| Check | Example rule |
|---|---|
| Metadata complete | group, type, label, device present |
| Device copy verified | VERIFIED, or explained |
| Gaps | none; or none within 0.25 s of an event label (fail) |
| Sample rate | measured within ±1 % of the expected measured rate |
| Duration | within the take sheet's range for its type |
| Lead-in / lead-out | quiet at start and end (thresholds from the physics, loosened if the user says so) |
| Saturation | no clipping at full scale, or flagged |
| Stuck channel | no channel constant for longer than N samples |
| Plausibility | per group (for example, rated current matches the site's pump) |
| Duplicates | same content imported twice under different labels |
| Clock | timestamps monotonic; device and phone clocks agree |

Plus **catalogue-wide** checks: coverage against the protocol's targets (per group and type), and missing takes.

### 4. Viewer

- Linked plots of all channels, sharing a time axis. Show the stored value on hover, and the target's number format view (for example the float16 value the detector will see).
- **Gaps drawn as gaps.** Never connect across them.
- Event markers that can be dragged to confirm (stage 5).
- A whole-take overview plus a zoomed window. Use min/max decimation, so spikes survive zooming out.
- Threshold lines from the active detector, in both engineering units and stored value (R2).

### 5. Daily report

One HTML page per import batch: QA table, coverage vs targets, failures with reasons, printable. Operators read it the same day, so missing or bad takes can be re-recorded while the site is still set up.

## Artifacts

```
dashboard/
  ingest.py   store.py   qa.py   viewer/   report.py
data/
  imports/<sha16>/original.* + sha256.txt
  recordings/<recording_id>.parquet
  catalog.sqlite   catalogue.csv
data_synthetic/      (separate; never mixed)
```

## Gate

- The user's first real export imports with no manual fixes.
- A second import of the same export is a no-op.
- QA runs and the daily report is generated.
- The viewer shows a known gap as a gap.

## Claude vs human

| Claude (dashboard-engineer) | Human |
|---|---|
| Builds ingest, store, QA, viewer, report | Shares exports, reads the daily report, decides re-recordings, may loosen QA thresholds (logged as a decision) |

## Pitfalls

- **Identity by filename.** A shared export came back renamed. The import created duplicate recordings, and one site's data was double-counted in coverage. The fix was the content hash (R6).
- **"Helpful" interpolation.** A plot library joined points across a 4-second gap, and a reviewer read the line as a real plateau. Draw gaps; never bridge them (R7).
- **A lead-in check too strict.** A running pump is never perfectly quiet. The first QA flagged every take. The user loosened the threshold with a reason, recorded as a decision. Fine, as long as it is written down.
- **A gap at the worst place.** One drawdown take had 3 s missing right at the event. QA failed it. It was recovered from the device copy (stage 2's gap fill) and then passed, and the recovered copy replaced the gappy one with the link kept.

## Rules

R6, R7, R8, R9, R2.

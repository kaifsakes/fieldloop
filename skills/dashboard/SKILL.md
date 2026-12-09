---
name: dashboard
description: Stage 4 of fieldloop. Builds the analysis dashboard for any data format. Covers content-addressed ingest of the app's exports, the store, the viewer with gaps never bridged, a versioned QA check registry and a daily report. Use when the first real recordings arrive or when the export format changes.
---

# Stage 4: Dashboard (ingest, store, QA, viewer)

**Owner:** dashboard-engineer (spawn `fieldloop:dashboard-engineer`).
**Method:** `docs/fieldloop/04-dashboard.md`.
**Rules:** R6, R7, R8, R9.

## Steps
1. Pick the stack with the user. Default: Python with a local web UI (Dash, Streamlit or a small FastAPI + JS app), SQLite plus Parquet, running offline. Paths come from config. Stay in Python; if an ingest or QA pass is later measured too slow, run the check in `docs/fieldloop/14-python-or-rust.md` before moving any part of it to Rust.
2. **Ingest:**
   - SHA-256 of each file;
   - the original archived as `data/imports/<sha16>/`;
   - recordings identified by a hash of their sample block;
   - manifest read and cross-checked;
   - duplicates skipped and reported.
2b. **Holdout routing:** exports from roster role `holdout` go to `holdout/<group>/`, never to `data/`. They show only as counts and hashes. Agents can't write there, so give the user the import command to run.
3. **Store:** recordings (metadata, group, label, template, measured rate, detector hash), samples (raw + physical), imports, QA, events, groups.
4. **Viewer:** linked channels, overview with zoom, gaps shaded, event markers, thresholds in the target's units (with the stored value on hover).
5. **QA registry:**
   - one function per check, returning pass/warn/fail and a detail string;
   - results cached by check version;
   - catalogue-wide checks (duplicates, polarity per group).
   
   Agree tolerances with the user. Expect to loosen some after seeing real data, and log each change as a decision.
6. **Daily report:** QA summary and coverage against `DATA_PROTOCOL.md` amounts, printable.
7. **Synthetic generator** in the exact export format, writing to `data_synthetic/` only (R9).
8. **Tests** on the parsers, hashing and dedup, QA checks, and a round trip of a synthetic export.

## Gate
The user's first real export imports, deduplicates and QA-checks with no manual fixes, and the user has seen it in the viewer. Record it in STATUS.

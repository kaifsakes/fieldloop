---
name: checkpoint
description: Writes this role's resume file so a fresh Claude session can continue from docs/STATUS.md plus docs/checkpoints/<role>.md alone. Also updates the role's STATUS row and appends to STATUS_LOG. Use before long tasks, when context is getting full, before stopping, and whenever the user says "checkpoint".
---

# Checkpoint (R35)

1. **Identify your role.** If unclear, ask.
2. **Rewrite `docs/checkpoints/<role>.md`** from the template. Rewrite it, don't append; move superseded content to `docs/checkpoints/<role>_history.md`. Sections:
   - `Written: <YYYY-MM-DD HH:MM> by <role> (session <name if known>)`;
   - `NOW`: one or two lines, the exact state, with versions and hashes;
   - `Next`: numbered and concrete, each with its owner (you / the user / another role);
   - `Waiting on`: who, for what, since when;
   - `Uncommitted work`: paths and why they're not committed;
   - `Rules from the user (dated)`: copy every standing instruction you were given;
   - `Commands`: build, test and run commands that worked, with paths;
   - `Recovery`: what to do if the last step left things half-done.
3. **Update your STATUS row** (dated, signed with your role) and the "Updated" line. Move stale rows to `STATUS_LOG.md`.
4. **Append one line to `docs/STATUS_LOG.md`:** `YYYY-MM-DD HH:MM: <role> checkpoint: <state in one line>`.
5. **Commit your own paths** (explicit `git add`), with the subject `docs(<role>): checkpoint, <state>`.
6. **Test it.** Could a session that reads only STATUS and this file continue without asking? If not, add what's missing.

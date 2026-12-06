#!/usr/bin/env node
// SessionStart: in a fieldloop project, remind the session how to resume.
// Prints to stdout (added to the session's context). Silent elsewhere.
import { existsSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

import { readFileSync as rf } from "node:fs";
let source = "";
try { source = JSON.parse(rf(0, "utf8") || "{}").source || ""; } catch { /* no stdin */ }
const dir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
if (!existsSync(join(dir, "docs/PROJECT.md")) || !existsSync(join(dir, "docs/STATUS.md"))) process.exit(0);

const status = readFileSync(join(dir, "docs/STATUS.md"), "utf8").split("\n");
const head = status.filter((l) => /^\*\*(Updated|Loop turn)/.test(l)).join("\n");
const ageDays = (Date.now() - statSync(join(dir, "docs/STATUS.md")).mtimeMs) / 86400000;
const halt = status.some((l) => /^\s*[-*]\s.*\bHALT\b/.test(l) && !/RESUMED|Legend/.test(l));

let out = `fieldloop project detected. Before anything else: read CLAUDE.md, docs/PROJECT.md, docs/STATUS.md and your role's docs/checkpoints/<role>.md (default role: loop-lead), then tell the user your role and the one-line state.\n${head}`;
if (ageDays > 3) out += `\nNOTE: docs/STATUS.md was last modified ${ageDays.toFixed(0)} days ago; check it is still true before relying on it.`;
if (halt) out += `\nWARNING: STATUS mentions a HALT. Field sessions stay stopped until the truth loop (L3) closes.`;
if (source === "compact") out += `\nCONTEXT WAS JUST COMPACTED: run the checkpoint skill now (rewrite docs/checkpoints/<role>.md and your STATUS row) before continuing, so nothing from before the compaction is lost (R35).`;
process.stdout.write(out + "\n");

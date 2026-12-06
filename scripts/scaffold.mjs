#!/usr/bin/env node
// Scaffold a fieldloop project into a target directory (default: cwd).
// Copies CLAUDE.md, AGENTS.md, SKILLS.md, the playbook and the templates.
// Never overwrites: existing files are skipped and listed.
// Usage: node scaffold.mjs [targetDir]
import { existsSync, mkdirSync, readFileSync, writeFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const DEST = resolve(process.argv[2] ?? process.cwd());
const T = (f) => join(ROOT, "templates", f);
const ROLES = ["loop-lead", "hardware-researcher", "firmware-engineer", "app-engineer",
  "dashboard-engineer", "emulator-engineer", "pattern-researcher", "validator", "field-analyst", "reviewer"];
const today = new Date().toISOString().slice(0, 10);
const written = [], skipped = [];

function put(rel, content) {
  const p = join(DEST, rel);
  if (existsSync(p)) { skipped.push(rel); return; }
  mkdirSync(dirname(p), { recursive: true });
  writeFileSync(p, content);
  written.push(rel);
}
const copy = (src, rel, map = (s) => s) => put(rel, map(readFileSync(src, "utf8")));

// 1. Operating files (CLAUDE.md goes beside an existing one, never over it)
copy(join(ROOT, "CLAUDE.md"), existsSync(join(DEST, "CLAUDE.md")) ? "CLAUDE.fieldloop.md" : "CLAUDE.md");
copy(join(ROOT, "AGENTS.md"), "AGENTS.md");
copy(join(ROOT, "SKILLS.md"), "SKILLS.md");

// 2. The playbook, so every session can read the method without the plugin path
for (const f of readdirSync(join(ROOT, "playbook"))) {
  const src = join(ROOT, "playbook", f);
  if (statSync(src).isFile()) copy(src, join("docs/fieldloop", f));
}

// 3. Project documents from templates
const map = {
  "PROJECT.md": "docs/PROJECT.md", "STATUS.md": "docs/STATUS.md", "STATUS_LOG.md": "docs/STATUS_LOG.md",
  "DECISIONS.md": "docs/DECISIONS.md",
  "CONSTRAINTS.md": "docs/hardware/CONSTRAINTS.md", "EMULATOR_SPEC.md": "docs/hardware/EMULATOR_SPEC.md",
  "OPEN_QUESTIONS.md": "docs/hardware/OPEN_QUESTIONS.md", "HARDWARE_CHECKS.md": "docs/hardware/HARDWARE_CHECKS.md",
  "PHYSICS.md": "docs/hardware/PHYSICS.md",
  "PROTOCOL.md": "docs/contract/PROTOCOL.md", "DATA_FORMAT.md": "docs/contract/DATA_FORMAT.md",
  "golden_vectors.txt": "docs/contract/vectors/protocol.txt",
  "DATA_PROTOCOL.md": "docs/data/DATA_PROTOCOL.md", "FIELD_SESSION.md": "docs/data/FIELD_SESSION.md",
  "roster.csv": "docs/data/roster.csv",
  "RESEARCH_LOG.md": "research/RESEARCH_LOG.md", "RUN_LOG.md": "research/RUN_LOG.md", "PREREG.md": "research/PREREG.md",
};
for (const [src, rel] of Object.entries(map)) {
  copy(T(src), rel, (s) => s.replaceAll("<YYYY-MM-DD HH:MM>: project scaffolded", `${today} 00:00: project scaffolded`));
}
for (const role of ROLES) {
  copy(T("CHECKPOINT.md"), `docs/checkpoints/${role}.md`, (s) => s.replaceAll("<role>", role));
}
// Templates used later (deploy, field-verify, design-review) stay available in the project
for (const f of ["FIELD_REPORT.md", "RELEASE_MANIFEST.md", "DESIGN_DOC.md", "CHECKPOINT.md", "INTEGRATION_GUIDE.md", "PRODUCTION_DATA_SPEC.md", "AUDIT.md"]) copy(T(f), `docs/templates/${f}`);

// 4. Working folders
for (const d of ["docs/hardware/datasheets", "docs/reviews", "docs/design", "docs/handover", "research/ideas", "research/runs", "research/data_requests", "data/tuning",
  "research/field", "holdout", "releases", "firmware", "app", "dashboard", "emulator", "tools/bench", ".fieldloop"]) {
  put(join(d, ".gitkeep"), "");
}
put(".fieldloop/README.md", `# .fieldloop

Local control files for fieldloop hooks.

- \`holdout_open\`: create this file (the user, not an agent) to allow ONE reading of \`holdout/\`. Delete it after the run.
`);

console.log(`fieldloop scaffold → ${DEST}`);
console.log(`written (${written.length}):\n  ${written.join("\n  ")}`);
if (skipped.length) console.log(`skipped, already present (${skipped.length}):\n  ${skipped.join("\n  ")}`);

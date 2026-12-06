#!/usr/bin/env node
// PreToolUse guard for fieldloop projects (rule R32: humans hold the irreversible gates).
//  - Blocks flashing / installing / publishing commands: the agent must hand the exact command to the user,
//    who runs it themselves (in Claude Code: prefix with "! ").
//  - Blocks reading holdout/ unless the user created .fieldloop/holdout_open.
// Only active inside a fieldloop project (docs/PROJECT.md exists). Exit 2 = block, stderr goes to Claude.
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const dir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
if (!existsSync(join(dir, "docs/PROJECT.md"))) process.exit(0);

let input = {};
try { input = JSON.parse(readFileSync(0, "utf8") || "{}"); } catch { process.exit(0); }
const tool = input.tool_name || "";
const ti = input.tool_input || {};

const block = (why) => { process.stderr.write(`fieldloop human gate (R32): ${why}\n`); process.exit(2); };

// Holdout: any tool reading or writing holdout/ needs the user's one-time opening.
const holdoutOpen = existsSync(join(dir, ".fieldloop/holdout_open"));
const sealed = (why) => block(`the holdout is sealed (${why}). Ask the user to open it once (they create .fieldloop/holdout_open), per the validate skill. Do not work around this.`);
const pathHit = (p) => typeof p === "string" && /(^|\/)holdout(\/|$)/.test(p.replace(/^\.\//, ""));
if (!holdoutOpen && [ti.file_path, ti.notebook_path, ti.path].some(pathHit)) sealed(`${tool} on holdout/`);
if (!holdoutOpen && tool === "Glob" && /(^|\/)holdout(\/|$)/.test(String(ti.pattern || ""))) sealed("glob over holdout/");

if (tool !== "Bash") process.exit(0);
const cmd = String(ti.command || "");
// Ignore text inside quotes (grep patterns, commit messages, echo) so mentions are not mistaken for actions.
const bare = cmd.replace(/'[^']*'/g, "''").replace(/"[^"]*"/g, '""');

if (!holdoutOpen && /(^|[\s=;&|(])(\.\/)?holdout\//.test(bare)) sealed("command touches holdout/");
if (!holdoutOpen && /\b(ls|cd|cp|mv|cat|head|tail|find|tar|zip|unzip|rsync|du)\b[^|;&]*\s(\.\/)?holdout(\s|$)/.test(bare)) sealed("command touches holdout");

const GATES = [
  [/\bSTM32_Programmer_CLI\b|\bst-flash\b|\bopenocd\b.*\bprogram\b|\bpyocd\s+(flash|load)\b|\bJLink(Exe)?\b|\bnrfjprog\b.*--program|\bnrfutil\b.*(dfu|program)/i, "flashing a board"],
  [/\besptool(\.py)?\b.*\bwrite[_-]flash\b|\bidf\.py\b.*\bflash\b|\bpio\b.*\b(upload|-t\s*upload)\b|\bplatformio\b.*\bupload\b|\bwest\s+flash\b|\barduino-cli\s+upload\b|\bpicotool\s+load\b|\bdfu-util\b.*-D|\bavrdude\b.*-U\s*flash/i, "flashing a board"],
  [/\badb\b(\s+-s\s+\S+)?\s+(install|install-multiple|uninstall|push)\b|\badb\b.*\bshell\s+pm\s+install\b|\bflutter\s+(install|run)\b|\bgradlew?\b[^|;&]*\binstall\w*|\bxcrun\s+devicectl\b.*install|\bios-deploy\b/i, "installing on the user's device"],
  [/\bgh\s+release\s+(create|upload|edit)\b|\bgit\s+push\b.*--tags|\bnpm\s+publish\b|\btwine\s+upload\b/i, "publishing a release"],
  [/\bota\b.*--(send|push|deploy)\b|fw_ota|ota_push/i, "pushing an OTA update"],
];
for (const [re, what] of GATES) {
  if (re.test(bare)) {
    block(`${what} is a human step. Do not run it. Give the user the exact command, what must be idle first, and what you will verify afterwards. The user can run it in Claude Code by typing "! <command>".`);
  }
}
process.exit(0);

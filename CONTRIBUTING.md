# Contributing to fieldloop

fieldloop is a method first and tooling second. The most valuable contributions are **lessons from running the loop** on real hardware.

## Ways to contribute
- **A rule or pitfall you learned the hard way.** Open an issue with:
  - the symptom;
  - the cause;
  - how you caught it;
  - the rule that would have prevented it.
  
  Rules belong in `playbook/RULES.md` (new IDs are appended, never renumbered), and stories go in `playbook/13-pitfalls.md`.
- **A new example domain.** For example a different target type (an FPGA block, a cloud stream processor, a TinyML accelerator). Put it in `examples/<name>/`, fictional or with data you have the rights to publish, and mark every number as illustrative or real.
- **Skill and agent improvements.** Keep the skills short and procedural: steps, gate, rules cited. Method detail belongs in the playbook.
- **Templates.** Keep them fill-in-the-blanks, with one owner per document.

## Conventions
- Use the existing vocabulary: stages 0–11, rules R1…, roles and loops L1–L6 (see `AGENTS.md`).
- `CLAUDE.md`, `AGENTS.md` and `SKILLS.md` at the repo root are **copied into user projects** by `scripts/scaffold.mjs`. Write them for a Claude session working *in a fieldloop project*, not for someone editing this repo.
- Animated README images come from `assets/src/make_svgs.py`. Edit the script, not the SVGs.
- Check the plugin before a pull request: `claude plugin validate .`
- Test the scaffold in a throwaway directory: `node scripts/scaffold.mjs /tmp/fl-test`
- Never commit real personal data or third-party datasheets.

## License
By contributing you agree that code, skills, agents, hooks, scripts and templates are licensed under Apache-2.0, and that playbook text and examples are licensed under CC BY 4.0.

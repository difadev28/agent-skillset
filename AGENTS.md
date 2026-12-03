# Repository Guidelines: agent-skills-hub

This repository is the Single Source of Truth for portable AI engineering **Skills**, **Agents**, and **Rules** shared across **Orca**, **Antigravity**, and **Claude Code**.

## Core Architectural Principles

1. **Single Source of Truth**: Never duplicate a skill across runtime folders. Author once in `skills/`, `agents/`, or `rules/` and sync via `bin/hub install`.
2. **Progressive Disclosure**: Keep every `SKILL.md` concise (target under 180 lines; validator warns above 250 lines). Put deep checklists, templates, and reference guides in `skills/<name>/references/` and link to them with relative markdown links.
3. **Runtime Portability**: Avoid runtime-locked tool names inside portable skills unless explicitly scoped in a conditional note. Skills must work cleanly whether invoked by Antigravity or Claude inside Orca.
4. **Context Budget Discipline**: Keep rule files in `rules/` tight and high-signal (strictly under 24,000 bytes per file; warn above 12,000 bytes). Never add generic advice models already follow.
5. **Safe Syncing**: `scripts/sync.py` must never overwrite or delete files/symlinks not managed by this repository unless `--force` is explicitly passed.

## Adding or Modifying Content

- Scaffold new items with `./bin/hub new <skill|agent|rule> <kebab-case-name>`.
- Use lowercase `kebab-case` for all skill directory names, agent filenames, and rule filenames.
- Write `description` fields in third-person, stating clearly **what** the skill/agent does and **when** it should be triggered.
- Always run `./bin/hub validate --strict` before finishing changes.
- Update the catalog table in `README.md` whenever adding, renaming, or removing a skill, agent, or rule.

## Verification Commands

```bash
./bin/hub validate --strict
./bin/hub list
./bin/hub install --dry-run
```

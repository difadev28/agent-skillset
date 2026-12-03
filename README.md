# agent-skills-hub

Single Source of Truth repository for portable AI engineering **Skills**, **Agents**, and **Rules** designed for **Orca** workspaces running **Antigravity** and **Claude Code**.

## Architecture

Instead of maintaining duplicate copies across `.claude/` and `~/.gemini/config/`, everything is authored once in standard open formats and safely symlinked to each runtime via `./bin/hub`:

```text
agent-skills-hub/                 # Single Source of Truth (this repo)
├── skills/<name>/SKILL.md        # Portable Agent Skills (progressive disclosure)
├── agents/<name>.md              # Specialist agents (Claude subagents & Antigravity/Orca personas)
├── rules/<name>.md               # Concise engineering & security guardrails (<24 KB)
├── bin/hub                       # Zero-dependency CLI (validate, list, install, uninstall, status, new)
├── scripts/                      # Python 3 stdlib validator & safe symlink manager
└── templates/                    # Scaffolds for new skills, agents, and rules
```

### Runtime Mapping (Global & Per-Project)

| Artifact | Canonical Source | Antigravity (Global / Project) | Claude Code (Global / Project) |
| :--- | :--- | :--- | :--- |
| **Skills** | `skills/<name>/` | `~/.gemini/config/skills/<name>`<br>`<repo>/.agents/skills/<name>` | `~/.claude/skills/<name>`<br>`<repo>/.claude/skills/<name>` |
| **Agents** | `agents/<name>.md` | `~/.gemini/config/agents/<name>.md`<br>`<repo>/.agents/agents/<name>.md` | `~/.claude/agents/<name>.md`<br>`<repo>/.claude/agents/<name>.md` |
| **Rules** | `rules/<name>.md` | `~/.gemini/config/rules/<name>.md`<br>`<repo>/.agents/rules/<name>.md` | `~/.claude/rules/<name>.md`<br>`<repo>/.claude/rules/<name>.md` |

> **Orca compatibility**: Orca launches Antigravity and Claude Code workers using their native discovery paths. Syncing globally makes this hub available to every Orca session and worker automatically—while leaving Orca's built-in skills (such as `orchestration`) untouched.

---

## Quickstart

Requires only `bash` and `python3` (standard library only, no external packages).

```bash
# 1. Inspect available skills, agents, and rules
./bin/hub list

# 2. Validate frontmatter, naming, relative links, and size budgets
./bin/hub validate --strict

# 3. Preview global symlinks before changing anything
./bin/hub install --dry-run

# 4. Install globally for both Antigravity & Claude Code
./bin/hub install

# 5. Check link status
./bin/hub status -v
```

### Targeted & Per-Project Usage

```bash
# Install into a specific project (.agents/ and .claude/)
./bin/hub install --project /path/to/your-repo

# Install only for Claude or only for Antigravity
./bin/hub install --target claude
./bin/hub install --target antigravity

# Install specific categories or items only
./bin/hub install --only skills,rules
./bin/hub install --items code-review,systematic-debugging,staff-reviewer

# Clean up stale symlinks after renaming or deleting items in this hub
./bin/hub install --prune

# Safely uninstall only symlinks managed by this hub
./bin/hub uninstall
```

### Safety Guarantees

- **Non-destructive by default**: `./bin/hub install` and `uninstall` verify that a symlink resolves inside this repository before modifying or removing it. External/unmanaged skills (e.g. `~/.gemini/config/skills/orchestration`) are never overwritten unless `--force` is explicitly passed.
- **Instant updates**: Because items are symlinked, editing a skill in this repository immediately updates both Antigravity and Claude Code sessions without re-copying files.

---

## Catalog

### Skills (`skills/`)

| Skill | Purpose | Reference Docs |
| :--- | :--- | :--- |
| `code-review` | Priority-tiered (P0–Nit) Staff-level diff & PR review workflow | `references/review-checklist.md` |
| `git-pr-workflow` | Atomic commit hygiene, pre-push verification, and structured PR descriptions | `references/pr-template.md` |
| `systematic-debugging` | Scientific reproduce -> isolate -> hypothesize -> fix -> regression-test flow | `references/debugging-playbook.md` |
| `testing-strategy` | Risk-based unit/integration/contract test design and anti-flake discipline | `references/test-patterns.md` |
| `architecture-rfc` | Decision-oriented technical design docs (RFC) & ADRs with rollout/rollback plans | `references/rfc-template.md` |

### Agents (`agents/`)

| Agent | Focus |
| :--- | :--- |
| `staff-reviewer` | Adversarial Staff Engineer code, security, and design reviewer |
| `incident-debugger` | Root-cause investigator for bugs, regressions, and production incidents |
| `test-architect` | Test coverage strategist and flaky-test eliminator |

### Rules (`rules/`)

| Rule | Focus |
| :--- | :--- |
| `engineering-standards` | Minimal cohesive diffs, fail-fast error handling, mandatory verification before completion |
| `security-hygiene` | Secrets protection, injection/XSS prevention, authz verification, destructive-command guardrails |

---

## Authoring New Skills, Agents, or Rules

```bash
# Scaffold from templates/
./bin/hub new skill api-design
./bin/hub new agent security-auditor
./bin/hub new rule database-migrations

# Validate before syncing
./bin/hub validate --strict

# Sync new items
./bin/hub install
```

### Quality Standards Enforced by `./bin/hub validate`

1. **Naming**: Lowercase `kebab-case` for all skill folders, agent files, and rule files; frontmatter `name` must match the filename/directory.
2. **Triggerability**: Every skill and agent must include a clear third-person `description` explaining *what* it does and *when* to activate it.
3. **Progressive Disclosure**: `SKILL.md` should stay concise (warning above 250 lines); put lengthy checklists and templates under `references/`.
4. **Link Integrity**: Every relative Markdown link in `SKILL.md`, agents, and rules is verified to exist on disk.
5. **Context Budget**: Rule files are enforced strictly below Antigravity's 24 KB per-file cap (warning above 12 KB) to preserve token budget.

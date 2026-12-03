---
name: git-pr-workflow
description: >-
  Disciplined Git branching, atomic commit structuring, pre-push verification,
  and Pull Request authoring workflow. Use when the user asks to prepare commits,
  clean up branch history, write a PR description, or ship a branch cleanly.
---

# Git & PR Workflow

Prepare clean, reviewable Git commits and high-signal Pull Requests that minimize reviewer cognitive load.

## Workflow

1. **Inspect Workspace State**
   - Run `git status`, `git branch --show-current`, and `git diff --stat`.
   - Confirm you are not committing directly onto protected branches (`main`, `master`, `production`) unless explicitly requested.
   - Check for untracked debug files, `.env` secrets, or unintended lockfile/formatting churn.

2. **Run Pre-Commit / Pre-Push Verification**
   - Run the project's tests, linter, and typechecker on affected modules before committing.
   - Review the full diff (`git diff --staged`) line by line before finalizing the commit.

3. **Craft Atomic Commits**
   - Group changes by logical unit (e.g., refactor separate from behavior change, schema migration separate from feature).
   - Follow Conventional Commits when the repo uses them (or match `git log -n 10 --oneline`):
     - Format: `<type>(<scope>): <imperative summary>` (<= 72 chars)
     - Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `ci`
   - Explain **why** in the commit body when the motivation is non-obvious; never just restate the diff.

4. **Author the Pull Request**
   - Use [pr-template.md](./references/pr-template.md) to draft a clear PR title and description covering:
     - **Context / Why** (problem statement or linked issue)
     - **What Changed** (high-level architectural summary, not a file-by-file transcript)
     - **Verification** (exact commands run and observed results, screenshots for UI changes)
     - **Risk & Rollback** (migration impact, feature flags, rollback path)

## Safety Guardrails

- Never run `git push --force`, `git reset --hard`, or history rewrites on shared branches without explicit user approval.
- Never bypass hooks (`--no-verify`) unless the user explicitly asks and understands why.
- Never commit secrets, credentials, or local machine paths.

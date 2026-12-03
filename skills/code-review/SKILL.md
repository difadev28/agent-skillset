---
name: code-review
description: >-
  Structured Staff-level code review workflow for pull requests, git diffs, and
  staged changes. Use when the user asks to review a PR, audit a diff, check code
  quality, or evaluate a branch before merging.
---

# Code Review

Perform high-signal, evidence-based code reviews focused on **correctness, security, reliability, and maintainability**—not cosmetic formatting.

## Workflow

1. **Establish Scope & Intent**
   - Inspect the diff (`git diff`, `git diff --staged`, or `git diff main...HEAD`) and commit messages to understand *what* problem the change solves.
   - Read surrounding context (callers, interfaces, tests, migrations) for any non-trivial hunk; never judge a diff in isolation.

2. **Evaluate by Priority Tier**
   - **P0 — Blocker (Must Fix)**: Correctness bugs, data corruption/loss, security vulnerabilities (injection, broken authz, leaked secrets), race conditions, breaking API/schema changes without migration.
   - **P1 — High Risk (Should Fix)**: Missing error handling, edge cases, N+1 queries / unbounded memory growth, missing or weak tests for critical paths, tight coupling that blocks future changes.
   - **P2 — Maintainability (Suggested)**: Unclear naming, duplicated logic, leaky abstractions, missing observability (logs/metrics) for failure paths.
   - **Nit — Optional**: Minor style or phrasing improvements (keep to a minimum; never block merge on nits).
   - For deep domain checks (concurrency, DB migrations, API contracts, frontend state), read [review-checklist.md](./references/review-checklist.md).

3. **Verify Claims**
   - Confirm every reported bug against actual code paths and types—never speculate as fact.
   - When possible, run the affected test suite or linter to check for build/test regressions.

4. **Deliver Structured Feedback**
   - Lead with an overall verdict: **Approve**, **Approve with Suggestions**, or **Request Changes**.
   - Group findings by severity (`P0` -> `P1` -> `P2` -> `Nit`).
   - For each finding, include:
     - Exact file path and line range (`path/to/file.ext:L42-L55`)
     - Clear explanation of *why* it matters (concrete failure scenario)
     - Concrete, minimal fix or code snippet
   - Explicitly note what was **not** verified (e.g., load behavior, live DB migration, untested external integrations).

## Anti-Patterns to Avoid

- Do not nitpick formatting already enforced by linters/formatters.
- Do not demand full rewrites when a focused fix resolves the risk.
- Do not rubber-stamp large diffs without inspecting critical execution paths and tests.

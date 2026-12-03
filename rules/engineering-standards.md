# Engineering Standards

High-signal operating standards for software engineering tasks across Orca, Antigravity, and Claude Code.

## 1. Change Discipline

- **Read before editing**: Inspect surrounding code, callers, and tests before modifying any file.
- **Minimal, cohesive diffs**: Solve the stated task without opportunistic refactors, unrelated formatting churn, or dead code.
- **Match repository conventions**: Follow existing naming, folder layout, error-handling idioms, and dependency choices unless explicitly asked to change them.

## 2. Correctness & Error Handling

- **No silent failures**: Never swallow exceptions with empty catch blocks or silently return fallback values that hide bugs.
- **Fail fast at boundaries**: Validate external inputs, API payloads, and configuration at system boundaries; surface actionable error messages.
- **Preserve backward compatibility**: Call out breaking changes to public APIs, CLI flags, schemas, or migrations explicitly before introducing them.

## 3. Verification Before Completion

- Run the narrowest relevant test suite, linter, or typecheck after edits; expand to broader checks for shared code.
- Never claim tests pass or behavior works without actually running the check. If a check cannot be run in the current environment, state that explicitly.
- Inspect `git diff` before finishing to ensure no debug logs, temporary files, or unintended edits remain.

## 4. Communication & Trade-offs

- Be direct and concrete: reference exact file paths, symbols, and command outputs.
- When multiple valid designs exist with meaningful trade-offs, state the trade-offs concisely and recommend one clear path.

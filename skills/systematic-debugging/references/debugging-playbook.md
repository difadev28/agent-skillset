# Debugging Playbook by Failure Class

## 1. Regressions ("It Worked Yesterday")

- Run `git bisect` with an automated pass/fail script when the commit range is > 5 commits.
- Check dependency lockfile diffs, runtime version changes, and CI environment variables.

## 2. Flaky Tests

- Run the failing test in isolation vs. inside the full suite (detects shared state / test pollution).
- Run the test 10–20 times in a loop to measure flake rate.
- Common culprits: real wall-clock timers (`sleep`), random seeds, unordered map/DB iteration without `ORDER BY`, shared ports/temp files, unawaited async work.

## 3. Concurrency & Race Conditions

- Inspect shared mutable state, caches, singleton clients, and read-modify-write DB sequences.
- Use language race detectors where available (`go test -race`, TS/JS unhandled rejection tracking, DB transaction isolation review).
- Verify idempotency keys and locking boundaries.

## 4. Environment & Config Drift

- Compare working vs. broken environments: runtime version, OS/arch, env vars (names/presence—never dump secret values), timezone, locale, file permissions.
- Check for stale build artifacts or caches (`dist/`, `.next/`, `__pycache__/`, container layers).

## 5. Performance Regressions

- Profile before optimizing—measure CPU, memory, and I/O hotspots.
- Check query plans (`EXPLAIN ANALYZE`), N+1 loops, unbounded retries, missing pagination, or accidental synchronous I/O in hot paths.

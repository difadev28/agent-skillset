---
name: testing-strategy
description: >-
  Risk-based test design, regression test authoring, and anti-flake verification
  strategy across unit, integration, and contract layers. Use when adding tests,
  improving test coverage, designing a test plan, or fixing brittle/flaky tests.
---

# Testing Strategy

Write deterministic, high-leverage tests that protect **behavior and invariants**, not internal implementation details.

## Workflow

1. **Map Risk & Invariants**
   - Identify the critical user/business behaviors, boundary conditions, failure modes, and security/data invariants affected by the change.
   - Match the existing test runner, helpers, fixtures, and directory conventions in the repository.

2. **Choose the Right Test Layer**
   - **Unit tests**: Pure business logic, parsing, edge cases, state transitions, error handling. Fast (<10ms), zero network/DB.
   - **Integration tests**: DB queries, migrations, HTTP handlers, serialization, auth middleware, queue consumers against real or faithful local dependencies.
   - **Contract / E2E tests**: Critical cross-service or end-to-end user journeys (keep small, focused, and deterministic).
   - Consult [test-patterns.md](./references/test-patterns.md) for boundary tables, mocking rules, and anti-flake patterns.

3. **Write High-Signal Test Cases**
   - Cover: happy path, boundary values (0, 1, max, empty, null), invalid input rejection, idempotency/retries, and permission/authz denials.
   - Use **Arrange -> Act -> Assert** structure with explicit, descriptive test names stating the scenario and expected outcome.
   - Mock only external system boundaries (network, clock, randomness)—never mock the unit under test or over-mock internal helpers.

4. **Verify Determinism & Effectiveness**
   - For bug fixes, verify the test **fails** against the buggy behavior and **passes** with the fix.
   - Run the new tests multiple times if concurrency, time, or I/O is involved to ensure zero flakiness.
   - Run the broader module suite to verify no test pollution or broken fixtures.

## Output Expectations

- Summarize the test matrix (what layers and cases were covered).
- Report exact test commands executed and pass/fail counts.
- Flag any untested risk areas (e.g., third-party webhook behavior requiring staging).

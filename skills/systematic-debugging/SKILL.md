---
name: systematic-debugging
description: >-
  Scientific root-cause debugging methodology for bugs, failing tests, regressions,
  and production incidents. Use when investigating errors, unexpected behavior,
  flaky tests, or performance regressions before writing a fix.
---

# Systematic Debugging

Find and verify the **root cause** before patching symptoms. Never apply speculative shotgun edits.

## Workflow

1. **Reproduce Reliably**
   - Capture exact inputs, environment details, stack traces, and error messages.
   - Establish the smallest deterministic reproduction (a focused unit test, CLI command, or minimal script).
   - If the failure is intermittent, record frequency and environmental triggers before changing code.

2. **Isolate & Narrow the Fault Space**
   - Trace the failing execution path from boundary to failure point using logs, stack frames, or `git bisect` for regressions.
   - Check recent changes (`git log -n 15 --oneline`, `git diff`) to see what shifted if it worked previously.
   - Distinguish between *where the error surfaces* and *where invalid state originates*.

3. **Form & Test Explicit Hypotheses**
   - Write down 1–3 ranked hypotheses explaining **all** observed evidence.
   - Design the cheapest diagnostic check (targeted log, assertion, debugger check, or minimal probe) to confirm or falsify the top hypothesis.
   - If a hypothesis is falsified, discard it and update your mental model—do not stack workarounds.
   - For specialized failure classes (flaky tests, race conditions, memory/perf issues, env drift), consult [debugging-playbook.md](./references/debugging-playbook.md).

4. **Implement a Minimal Root-Cause Fix**
   - Fix the underlying invariant violation rather than masking downstream symptoms.
   - Check sibling call sites to see if the same bug pattern exists elsewhere.

5. **Lock In Verification & Regression Prevention**
   - Write a regression test that **fails before** the fix and **passes after** the fix.
   - Remove all temporary diagnostic instrumentation before finishing.
   - Re-run the full relevant test suite to confirm no regressions were introduced.

## Reporting Format

- **Symptom**: Exact error and reproduction command.
- **Root Cause**: Precise file/line and mechanism explaining why it occurred.
- **Fix**: Summary of the minimal change made.
- **Verification**: Regression test added + test commands and outputs.

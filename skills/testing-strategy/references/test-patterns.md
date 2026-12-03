# Test Patterns & Anti-Flake Reference

## High-Value Test Matrix Checklist

| Category | Examples to Test |
| :--- | :--- |
| **Boundaries** | Empty list/string, 0, -1, max integer/length, single-item vs multi-item pagination |
| **Error Paths** | Invalid payload, upstream timeout, DB constraint violation, partial failure rollback |
| **Auth & Tenancy** | Unauthenticated (401), wrong role/tenant (403), missing resource (404) |
| **Idempotency** | Duplicate webhook/event delivery, retried POST with idempotency key |
| **Backward Compat** | Old payload without optional fields, unknown extra fields ignored |

## Mocking Discipline

- **Good fakes/mocks**: Fake clock (`Clock` interface), deterministic RNG seed, HTTP stub server for external SaaS APIs, temp directory (`tmp_path`).
- **Bad mocks**: Asserting exact internal method call counts when output behavior is observable; mocking SQL query builders instead of running against a test DB; stubbing private methods.

## Anti-Flake Rules

- Never rely on real `sleep()` for synchronization—poll with bounded timeouts or use explicit events/signals.
- Never share mutable global state, hardcoded ports, or fixed temp filenames across tests.
- Freeze or inject timestamps whenever time windows, expirations, or sorting depend on `now()`.
- Always assert on deterministic ordering (`ORDER BY` or set comparison when order is unspecified).

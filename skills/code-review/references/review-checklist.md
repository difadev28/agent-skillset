# Deep Code Review Checklist

Consult this reference when reviewing high-risk subsystems or large PRs.

## Correctness & Edge Cases

- Null / undefined / empty collections / zero / negative values handled explicitly?
- Off-by-one errors in pagination, slicing, retries, or time windows?
- Timezone, DST, and clock-skew assumptions safe (UTC stored, monotonic clock for durations)?
- Idempotency preserved for retried webhooks, jobs, or write endpoints?
- Partial failure handling: what happens if step 2 of 3 fails?

## Concurrency & State

- Shared mutable state guarded properly (locks, transactions, optimistic concurrency / version checks)?
- Check-then-act race conditions (TOCTOU) avoided?
- Async errors awaited and propagated (no unhandled promise rejections or leaked goroutines/tasks)?
- Timeouts and cancellation propagated across network/DB calls?

## Security

- AuthN AND AuthZ (object-level ownership / tenant isolation) enforced on every entry point?
- Untrusted input validated against strict schemas/allowlists?
- Queries parameterized; shell commands invoked without string interpolation?
- Secrets, PII, or tokens excluded from logs, error responses, and URLs?
- Rate limiting or resource caps in place for expensive endpoints?

## Database & Migrations

- Migration safe for zero-downtime deployment (expand-and-contract instead of destructive column drops/renames)?
- Large table `ALTER` or index creation non-blocking (`CONCURRENTLY` / online DDL)?
- Backfills batched to avoid lock contention and replication lag?
- Queries backed by appropriate indexes; no N+1 loops inside request handlers?

## API & Contracts

- Backward compatibility maintained for existing clients (additive fields, versioned breaking changes)?
- Error codes, status codes, and payload shapes consistent with service conventions?
- Pagination bounds enforced (`limit` capped)?

## Tests & Observability

- Tests assert behavior and failure modes—not brittle implementation details?
- New bug fixes accompanied by a regression test that fails without the fix?
- Critical failure paths emit structured logs/metrics with correlation IDs?

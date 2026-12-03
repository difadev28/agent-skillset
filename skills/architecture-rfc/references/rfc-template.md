# RFC & ADR Templates

## Technical Design Document (RFC) Template

```markdown
# RFC-XXXX: <Title>

- **Status**: Draft | In Review | Approved | Superseded
- **Author(s)**: <Name>
- **Date**: YYYY-MM-DD

## 1. Context & Problem Statement

Why are we solving this now? What fails or breaks if we do nothing?

## 2. Goals & Non-Goals

### Goals
- Measurable outcome 1

### Non-Goals
- Explicitly out of scope item 1

## 3. Proposed Architecture

High-level overview + component / sequence diagram.

### Data Model & API Contracts
- Schema changes, request/response payloads, invariants.

### Failure Modes & Mitigations
| Failure Mode | Blast Radius | Detection | Mitigation / Fallback |
| :--- | :--- | :--- | :--- |
| Dependency timeout | ... | ... | ... |

## 4. Alternatives Considered

| Option | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| Option A (Recommended) | ... | ... | Selected |
| Option B | ... | ... | Rejected because... |

## 5. Security, Privacy & Observability

- AuthN/AuthZ boundaries, PII handling, rate limits.
- Key metrics, structured logs, alerts.

## 6. Rollout & Rollback Plan

1. Expand schema / deploy dark-launched code behind `<feature_flag>`.
2. Backfill / shadow traffic validation.
3. Progressive rollout (1% -> 10% -> 50% -> 100%).
4. **Rollback**: Exact steps and data-safety guarantees.

## 7. Open Questions

- [ ] Question 1 (Owner: @name)
```

---

## Architecture Decision Record (ADR) Template

```markdown
# ADR-XXXX: <Decision Title>

- **Status**: Proposed | Accepted | Deprecated | Superseded by ADR-YYYY
- **Date**: YYYY-MM-DD

## Context
Forces, constraints, and problem requiring a decision.

## Decision
The concrete choice made, stated in active voice.

## Consequences
- **Positive**: Benefits gained.
- **Negative / Trade-offs**: Costs, risks, and follow-up obligations accepted.
```

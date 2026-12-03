---
name: architecture-rfc
description: >-
  Staff-level technical design document (RFC) and Architecture Decision Record
  (ADR) authoring workflow. Use when designing a new system, evaluating major
  refactors, comparing architectural alternatives, or documenting key technical
  decisions before implementation.
---

# Architecture RFC & ADR

Produce crisp, decision-oriented technical design documents grounded in real system constraints, explicit trade-offs, and safe rollout plans.

## Workflow

1. **Ground in Reality**
   - Inspect existing architecture, schemas, service boundaries, traffic/scale assumptions, and operational constraints in the codebase before proposing changes.
   - Clarify **Goals**, **Non-Goals**, and hard constraints (latency, consistency, cost, compliance, backward compatibility).

2. **Evaluate Alternatives Honestly**
   - Present at least **2–3 viable options** (including "Do nothing / minimal incremental change" when relevant).
   - Compare options across concrete dimensions: complexity, operational burden, scalability, migration risk, and reversibility.
   - Clearly state the **Recommended Option** and *why* its trade-offs are acceptable.

3. **Specify the Concrete Design**
   - Define data models / schemas, API contracts, component boundaries, failure modes, and security/authz boundaries.
   - Include a Mermaid architecture or sequence diagram when multiple components interact.
   - Detail observability (SLIs/metrics, logs, alerts), testing strategy, and **zero-downtime rollout + rollback plan**.

4. **Use the Right Document Format**
   - Choose **RFC** for multi-component features, migrations, or cross-team designs; choose **ADR** for focused, durable architectural choices.
   - Follow the templates in [rfc-template.md](./references/rfc-template.md).

## Quality Bar

- No hand-waving ("we will scale horizontally" without naming state/bottlenecks).
- Every irreversible or high-blast-radius decision must call out its failure mode and mitigation.
- Keep prose tight: prefer tables, concrete interfaces, and diagrams over walls of text.

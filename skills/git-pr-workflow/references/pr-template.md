# Pull Request Description Template

```markdown
## Summary

<!-- 1–3 sentences explaining WHY this change is needed and WHAT it achieves. -->

## Key Changes

- <High-level change 1 and design rationale>
- <High-level change 2>

## Verification

- [ ] Unit / integration tests executed: `<exact command>`
- [ ] Linter / typecheck passed: `<exact command>`
- [ ] Manual verification / edge cases checked: `<brief notes>`

## Risk & Rollout

- **Blast radius**: Low / Medium / High — <affected services or users>
- **Backward compatibility**: Safe / Breaking — <details if any>
- **Migrations / Config**: None / <required env vars or DB migrations>
- **Rollback plan**: Revert PR / toggle `<feature-flag>`

## Reviewer Focus

<!-- Optional: point reviewers to the trickiest 1–2 files or trade-offs. -->
```

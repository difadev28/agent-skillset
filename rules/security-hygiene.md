# Security Hygiene

Mandatory security guardrails for code changes, tool execution, and agent workflows.

## 1. Secrets & Credentials

- **Never hardcode secrets**: API keys, tokens, passwords, private keys, and connection strings with credentials must never be written to source files, tests, logs, or commit messages.
- **Keep `.env` out of VCS**: Verify `.env*` files containing real secrets are gitignored and use `.env.example` with placeholder values for documentation.
- **Redact sensitive output**: Do not print environment dumps (`env`, `printenv`) or raw credential files into chat transcripts or logs.

## 2. Input & Injection Safety

- **Parameterized queries only**: Never construct SQL, NoSQL, LDAP, or shell commands via raw string concatenation with untrusted input.
- **Safe command execution**: Prefer argument arrays over `shell=True` / `eval` / backtick interpolation; validate and constrain user-supplied paths against path traversal (`..`).
- **Output encoding**: Escape or sanitize untrusted content rendered into HTML, Markdown, or templates to prevent XSS.

## 3. Auth, Permissions & Dependencies

- **Least privilege**: Request minimal IAM scopes, file permissions, and token capabilities.
- **Verify authz on every entry point**: Authentication is not authorization—confirm resource ownership and role checks on every state-changing endpoint.
- **Destructive operations**: Never run destructive commands (`rm -rf`, `git push --force`, `git reset --hard`, production DB drops/migrations) without explicit user confirmation.

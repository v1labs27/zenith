# PRIVORA — Final Security Report

- **Authentication**: Clerk Core 3 RS256/JWKS verification (`iss`, `exp`, `iat`, `sub`, `azp`, optional `aud`).
- **Authorization**: Server-side `UserRepository` (`data/metadata/privora_users.db`) + `PolicyEngine`; uninvited sign-ups default to `PENDING` with zero banking privileges.
- **SQL Security**: `SQLSecurityEngine` (`sqlglot 30.41.0` AST allowlist), blocking writes, multi-statements, and restricted non-projection usage of masked columns.
- **Masking & Cryptography**: `REDACT`, type-specific `PARTIAL`, and domain-separated `HMAC-SHA256` (`PRIVORA_HMAC_KEY`).
- **Audit**: Fail-closed append-only `AuditRepository` (`data/metadata/privora_audit.db`).
- **Residual Limitations**: Repeated-query / small-group inference risks and single-instance in-memory rate limiting.

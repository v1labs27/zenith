# PRIVORA — Policy Rules (`config/policy_rules.json`, `policy_version = 1.0.0`)

- **Admin**: `PII_HIGH` -> `PARTIAL` (`last4`), `FINANCIAL_CONFIDENTIAL` -> `ALLOW`, `NON_SENSITIVE_CANDIDATE` -> `ALLOW`.
- **Support**: `SSN` -> `REDACT` (priority 200), `PII_HIGH` -> `PARTIAL` (`last4`), `FINANCIAL_CONFIDENTIAL` -> `PARTIAL` (`last4`).
- **Analyst**: `CARD_NUMBER` / `ACCOUNT_NUMBER` -> `HASH` (priority 200), `PII_HIGH` -> `REDACT`, `FINANCIAL_CONFIDENTIAL` -> `REDACT`.
- **Auditor**: `PII_HIGH` -> `REDACT`, `FINANCIAL_CONFIDENTIAL` -> `HASH`.
- **Reserved Actions**: `TOKENIZE`, `BUCKET`, `YEAR_ONLY`, `GENERALIZE` (rejected by `validate_policy_config` in Phase 05).

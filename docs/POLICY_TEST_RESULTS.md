# PRIVORA — Phase 05 Policy Test Results

- **Pytest**: `18 passed in 0.5s` (`backend/.venv/bin/pytest backend/tests -v`).
- **Demo (`scripts/run_policy_demo.py`)** on 120 catalog columns:
  - `Support`: `REDACT: 1`, `PARTIAL: 58`, `DENY: 61`.
  - `Analyst`: `REDACT: 53`, `HASH: 6`, `DENY: 61`.
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

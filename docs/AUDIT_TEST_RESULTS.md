# PRIVORA — Phase 08 Audit Test Results

- **Pytest**: `27 passed in 0.75s` (`backend/.venv/bin/pytest backend/tests -v`).
- **Demo (`scripts/run_audit_demo.py`)**:
  - Approved request lifecycle: `['ACCESS_ATTEMPT', 'QUERY_APPROVED', 'MASKING_APPLIED', 'RESPONSE_READY']`.
  - Denied request lifecycle: `['ACCESS_ATTEMPT', 'QUERY_DENIED']`.
  - Analytics: `total_events=6`, `unique_requests=2`, `approved=1`, `denied=1`.
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

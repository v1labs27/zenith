# PRIVORA — Phase 06 SQL Security Test Results

- **Pytest**: `21 passed in 0.7s` (`backend/.venv/bin/pytest backend/tests -v`).
- **Demo (`scripts/run_sql_security_demo.py`)**:
  - Approved: `SELECT cust_nm, mob_no FROM customers LIMIT 5` (`Support`) -> `PARTIAL` on both columns.
  - Rejected: `DROP TABLE customers` -> `UNSUPPORTED_STATEMENT`.
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

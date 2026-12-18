# PRIVORA — Phase 04 Classification Test Results

- **Pytest**: `15 passed in 0.50s` (`backend/.venv/bin/pytest backend/tests -v`).
- **Official SQLite Classification (`scripts/run_classification_demo.py --limit 50`)**:
  - Tables: **9**, Columns: **120**
  - `PII_HIGH`: **53**, `FINANCIAL_CONFIDENTIAL`: **14**, `NON_SENSITIVE_CANDIDATE`: **0**, `UNKNOWN`: **61**, `Review-Required`: **74** (counts may overlap).
  - Elapsed: **0.004s**
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

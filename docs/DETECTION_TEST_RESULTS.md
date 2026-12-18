# PRIVORA — Phase 03 Detection Test Results

Command: `backend/.venv/bin/pytest backend/tests -v`

- **13 passed** across Phase 00 (3), Phase 02 (6), and Phase 03 (4).
- **Official SQLite Scan (`scripts/run_detection_demo.py --limit 50`)**:
  - Scanned **9 tables, 120 columns, 59 findings** in **0.0316s**.
  - Notably detected `PAN_NUMBER` inside the ambiguously named `loan_applications.col_7`.
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

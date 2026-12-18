# PRIVORA — Phase 07 Masking Test Results

- **Pytest**: `24 passed in 0.73s` (`backend/.venv/bin/pytest backend/tests -v`).
- **Demo (`scripts/run_masking_demo.py`)** on `saffron_bank.db`:
  - `Support` (`SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 2`): `PARTIAL: 4` in `0.0059s`.
  - `Analyst` (`SELECT account_no FROM accounts LIMIT 2`): `HASH: 2` in `0.0058s`.
- **PostgreSQL Live Integration**: Remains **BLOCKED** (no `privora_dev` DB provisioned).

# PRIVORA — Phase 09 Cross-Database Test Results

- **Pytest**: `29 passed in 3.00s` (`backend/.venv/bin/pytest backend/tests -v`), including live PostgreSQL connectivity, least-privilege write-rejection, and schema/row-count parity (`129,260` rows across 9 tables).
- **Cross-Database Demo (`scripts/run_cross_database_demo.py`)**:
  - **SQLite**: 9 tables, 120 cols, `APPROVED` (`PARTIAL: 4`), `DENIED` (`UNSUPPORTED_STATEMENT`), `0.0385s`.
  - **PostgreSQL**: 9 tables, 120 cols, `APPROVED` (`PARTIAL: 4`), `DENIED` (`UNSUPPORTED_STATEMENT`), `0.2906s`.

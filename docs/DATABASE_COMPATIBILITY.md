# PRIVORA — Cross-Database Compatibility Assessment

## Available Resources vs. Tested Connectivity

| Backend | Software Available | Dataset Artifacts | Connectivity Tested |
| :--- | :--- | :--- | :--- |
| **SQLite** | `sqlite3 3.54.0` + Python `sqlite3` | `sql/sqlite/saffron_bank.db` (28 MB) | **Yes** — connected read-only (`?mode=ro`), 9 tables, 129,260 rows verified |
| **PostgreSQL** | `psql 18.4` (Homebrew) | `sql/postgres/01_schema.sql`, `02_data.sql` | **No** — no running server verified; `psycopg2` not installed in Phase 00 |
| **MySQL** | Not installed | `sql/mysql/01_schema.sql`, `02_data.sql` | **No** — no MySQL server or driver installed |

## Dialect & Metadata Differences

- **Metadata**: SQLite uses `sqlite_master` + `PRAGMA table_info/foreign_key_list`; PostgreSQL/MySQL use `information_schema` / `pg_tables`.
- **Identifiers**: `cards` uses uppercase column names (`CARD_REF`, `CARD_NO`), requiring consistent quoting/case-normalization.
- **Read-Only Enforcement**: SQLite supports `file:...?mode=ro` URI; PostgreSQL supports `set_session(readonly=True)` / `BEGIN READ ONLY`; MySQL supports `SET SESSION TRANSACTION READ ONLY`.

## Recommended Backends

1. **Primary (Immediate)**: **SQLite** (`?mode=ro`) — zero-config, verified, fast local execution.
2. **Secondary (Production-scale)**: **PostgreSQL** — full `sql/postgres/` scripts provided, `psql 18.4` available locally.

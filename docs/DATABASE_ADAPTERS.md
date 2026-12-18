# PRIVORA — Database Adapters (`backend/app/adapters/`)

## Architecture

- **`BaseDatabaseAdapter`** (`backend/app/adapters/base.py`): Abstract contract defining `connect()`, `disconnect()`, `health_check()`, `list_tables()`, `get_columns()`, `get_primary_keys()`, `get_foreign_keys()`, `get_indexes()`, `get_row_count()`, and `get_sample_rows()`.
- **`SQLiteAdapter`** (`backend/app/adapters/sqlite_adapter.py`): Read-only URI (`?mode=ro`), `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`, `enable_load_extension(False)`, and table-name allowlist validation.
- **`PostgreSQLAdapter`** (`backend/app/adapters/postgres_adapter.py`): Least-privilege read-only adapter using `psycopg2` with `default_transaction_read_only=on`, `statement_timeout`, and `set_session(readonly=True)`.
- **`AdapterRegistry`** (`backend/app/adapters/registry.py`): Maps `DatabaseEngine` (`sqlite`, `postgresql`, reserved `mysql`) to adapter implementations.

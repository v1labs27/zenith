"""Phase 02 database connectivity, read-only enforcement, and schema discovery tests."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.adapters.registry import get_database_adapter
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.schema_discovery import SchemaDiscoveryEngine

OFFICIAL_SQLITE_DB = Path(
    "/Users/bandaruvinay/ZEN_2k26/data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db"
)


def test_sqlite_connection_and_schema_discovery():
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_SQLITE_DB)
    adapter = get_database_adapter(cfg)
    try:
        hc = adapter.health_check()
        assert hc.healthy is True
        assert hc.engine == "sqlite"

        engine = SchemaDiscoveryEngine(adapter)
        schema = engine.discover_schema()
        assert len(schema.tables) == 9
        counts = {t.name: t.row_count for t in schema.tables}
        assert counts == {
            "accounts": 8000,
            "branches": 60,
            "cards": 6000,
            "customers": 5000,
            "international_customers": 300,
            "kyc_records": 5400,
            "loan_applications": 1500,
            "support_tickets": 3000,
            "transactions": 100000,
        }
    finally:
        adapter.disconnect()
        assert adapter._conn is None


def test_bounded_sample_retrieval():
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_SQLITE_DB, sample_limit=5)
    adapter = get_database_adapter(cfg)
    try:
        engine = SchemaDiscoveryEngine(adapter)
        samples = engine.get_bounded_samples("transactions", limit=3)
        assert samples.table_name == "transactions"
        assert samples.returned_count == 3
        assert len(samples.rows) == 3
    finally:
        adapter.disconnect()


def test_invalid_database_path_raises():
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=Path("/nonexistent/saffron.db"))
    adapter = get_database_adapter(cfg)
    with pytest.raises(FileNotFoundError):
        adapter.connect()


def test_readonly_enforcement_on_disposable_db(tmp_path: Path):
    disposable_db = tmp_path / "disposable.db"
    conn = sqlite3.connect(disposable_db)
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, val TEXT)")
    conn.execute("INSERT INTO t (val) VALUES ('ok')")
    conn.commit()
    conn.close()

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=disposable_db)
    adapter = get_database_adapter(cfg)
    try:
        adapter.connect()
        assert adapter._conn is not None
        with pytest.raises(sqlite3.OperationalError):
            adapter._conn.execute("INSERT INTO t (val) VALUES ('blocked')")
    finally:
        adapter.disconnect()


def test_invalid_database_config():
    with pytest.raises(ValidationError):
        DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=None)
    with pytest.raises(ValidationError):
        DatabaseConfig(engine=DatabaseEngine.POSTGRESQL, pg_database=None, pg_user=None)


def test_mysql_extensibility_reserved():
    cfg = DatabaseConfig(engine=DatabaseEngine.MYSQL)
    with pytest.raises(NotImplementedError):
        get_database_adapter(cfg)

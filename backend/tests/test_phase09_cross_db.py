"""Phase 09 live PostgreSQL & cross-database parity tests."""

from __future__ import annotations

import os
from pathlib import Path

import psycopg2
import pytest

from backend.app.adapters.registry import get_database_adapter
from backend.app.audit.engine import AuditEngine
from backend.app.audit.repository import AuditRepository
from backend.app.classification.engine import ClassificationEngine
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.execution_service import ProtectedQueryExecutionService
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.detection.engine import DetectionEngine
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.security.engine import SQLSecurityEngine

ROOT = Path(__file__).resolve().parents[2]
OFFICIAL_SQLITE = ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db"


def _load_env_if_present() -> None:
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def _pg_config() -> DatabaseConfig:
    _load_env_if_present()
    return DatabaseConfig(
        engine=DatabaseEngine.POSTGRESQL,
        pg_host=os.getenv("PRIVORA_PG_HOST", "localhost"),
        pg_port=int(os.getenv("PRIVORA_PG_PORT", "5432")),
        pg_database=os.getenv("PRIVORA_PG_DATABASE", "privora_dev"),
        pg_user=os.getenv("PRIVORA_PG_USER", "privora_readonly"),
        pg_password=os.getenv("PRIVORA_PG_PASSWORD"),
    )


def test_postgresql_live_connectivity_and_readonly():
    cfg = _pg_config()
    adapter = get_database_adapter(cfg)
    try:
        hc = adapter.health_check()
        assert hc.healthy is True
        assert hc.engine == "postgresql"

        # Verify runtime role cannot write
        with pytest.raises(psycopg2.Error):
            with adapter._conn.cursor() as cur:
                cur.execute("CREATE TABLE should_fail (id INT)")
        adapter._conn.rollback()
    finally:
        adapter.disconnect()


def test_cross_database_schema_parity_and_execution(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("PRIVORA_HMAC_KEY", "unit-test-strong-hmac-key-32bytes!!")
    sqlite_adapter = get_database_adapter(DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_SQLITE))
    pg_adapter = get_database_adapter(_pg_config())
    try:
        s_schema = SchemaDiscoveryEngine(sqlite_adapter).discover_schema()
        p_schema = SchemaDiscoveryEngine(pg_adapter).discover_schema()

        s_counts = {t.name: t.row_count for t in s_schema.tables}
        p_counts = {t.name: t.row_count for t in p_schema.tables}
        assert s_counts == p_counts
        assert sum(p_counts.values()) == 129260

        # Run full pipeline on PostgreSQL
        det = DetectionEngine(pg_adapter).scan(sample_limit=25)
        cls_summary = ClassificationEngine().classify(det)
        catalog = ClassificationEngine().build_catalog(cls_summary)
        policy_cfg = PolicyLoader(ROOT / "config/policy_rules.json").load()
        sec = SQLSecurityEngine(schema=p_schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        audit = AuditEngine(repository=AuditRepository(db_path=tmp_path / "pg_audit.db"))
        svc = ProtectedQueryExecutionService(adapter=pg_adapter, security_engine=sec, audit_engine=audit)

        user = UserContext(user_id="pg_sup", role=Role.SUPPORT, auth_context_ref="ref", authorized_databases=[p_schema.database_id])
        resp, _ = svc.execute("SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 2", user)
        assert resp.status == "APPROVED"
        assert resp.rows_returned == 2
        assert resp.masking_action_counts == {"PARTIAL": 4}
    finally:
        sqlite_adapter.disconnect()
        pg_adapter.disconnect()

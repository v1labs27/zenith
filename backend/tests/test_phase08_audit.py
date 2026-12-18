"""Phase 08 Persistent Audit and Accountability Engine tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.adapters.registry import get_database_adapter
from backend.app.audit.analytics import compute_audit_analytics
from backend.app.audit.engine import AuditEngine
from backend.app.audit.events import AuditEventType
from backend.app.audit.models import AuditEventRecord
from backend.app.audit.repository import AuditRepository
from backend.app.audit.sanitizer import sanitize_log_field
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.execution_service import ProtectedQueryExecutionService
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.security.engine import SQLSecurityEngine

OFFICIAL_DB = Path("/Users/bandaruvinay/ZEN_2k26/data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db")
CATALOG_DB = Path("/Users/bandaruvinay/ZEN_2k26/data/metadata/privora_catalog.db")


def test_sanitizer_prevents_log_injection():
    dirty = "user1\nFAKE_LOG_ENTRY=admin\r\t"
    clean = sanitize_log_field(dirty)
    assert "\n" not in clean
    assert "\r" not in clean


def test_audit_lifecycle_and_restart_persistence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("PRIVORA_HMAC_KEY", "unit-test-strong-hmac-key-32bytes!!")
    audit_db = tmp_path / "audit.db"
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_DB)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=CATALOG_DB).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(Path("config/policy_rules.json")).load()
        sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        audit_engine = AuditEngine(repository=AuditRepository(db_path=audit_db))
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec, audit_engine=audit_engine)

        user = UserContext(user_id="u1", role=Role.SUPPORT, auth_context_ref="ref", authorized_databases=[schema.database_id])
        resp_ok, _ = svc.execute("SELECT pan_no FROM kyc_records LIMIT 2", user)
        assert resp_ok.status == "APPROVED"

        resp_bad, _ = svc.execute("DROP TABLE customers", user)
        assert resp_bad.status == "DENIED"

        # Simulate restart by opening a fresh AuditRepository
        reopened = AuditEngine(repository=AuditRepository(db_path=audit_db))
        events_ok = reopened.get_request_events(resp_ok.request_id)
        assert [e.event_type for e in events_ok] == [
            AuditEventType.ACCESS_ATTEMPT,
            AuditEventType.QUERY_APPROVED,
            AuditEventType.MASKING_APPLIED,
            AuditEventType.RESPONSE_READY,
        ]
        analytics = reopened.get_analytics()
        assert analytics.unique_requests == 2
        assert analytics.approved_requests == 1
        assert analytics.denied_requests == 1
        assert analytics.total_events == 6
    finally:
        adapter.disconnect()


def test_fail_closed_when_audit_persistence_fails(tmp_path: Path):
    class FailingRepo(AuditRepository):
        def append(self, event: AuditEventRecord) -> None:
            raise OSError("disk full")

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_DB)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=CATALOG_DB).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(Path("config/policy_rules.json")).load()
        sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        failing_audit = AuditEngine(repository=FailingRepo(db_path=tmp_path / "a.db"))
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec, audit_engine=failing_audit)

        user = UserContext(user_id="u1", role=Role.SUPPORT, auth_context_ref="ref", authorized_databases=[schema.database_id])
        resp, audit = svc.execute("SELECT pan_no FROM kyc_records LIMIT 1", user)
        assert resp.status == "ERROR"
        assert resp.error_code == "AUDIT_UNAVAILABLE"
        assert resp.rows == []
        assert audit.access_decision == "AUDIT_FAILURE"
    finally:
        adapter.disconnect()

#!/usr/bin/env python3
"""Phase 08 CLI demonstration: persistent audit lifecycle, retrieval, and analytics."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.adapters.registry import get_database_adapter
from backend.app.audit.engine import AuditEngine
from backend.app.audit.repository import AuditRepository
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.execution_service import ProtectedQueryExecutionService
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.security.engine import SQLSecurityEngine


def main() -> int:
    os.environ.setdefault("PRIVORA_HMAC_KEY", "dev-only-ephemeral-hmac-key-32bytes!!")
    db_path = ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db"
    catalog_db = ROOT / "data/metadata/privora_catalog.db"
    audit_db = ROOT / "data/metadata/privora_audit.db"
    policy_file = ROOT / "config/policy_rules.json"

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=db_path)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=catalog_db).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(policy_file).load()
        sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        audit_engine = AuditEngine(repository=AuditRepository(db_path=audit_db))
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec, audit_engine=audit_engine)

        support = UserContext(
            user_id="demo_support",
            role=Role.SUPPORT,
            auth_context_ref="local-dev-demo-only",
            authorized_databases=[schema.database_id],
        )

        # 1. Authorized query
        resp_ok, _ = svc.execute("SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 2", support)
        print(f"Approved Request: {resp_ok.request_id} status={resp_ok.status} masking={resp_ok.masking_action_counts}")

        # 2. Denied query
        resp_bad, _ = svc.execute("DROP TABLE customers", support)
        print(f"Denied Request:   {resp_bad.request_id} status={resp_bad.status} code={resp_bad.error_code}")

        # 3. Reopen audit DB and retrieve
        reopened = AuditEngine(repository=AuditRepository(db_path=audit_db))
        ok_events = reopened.get_request_events(resp_ok.request_id)
        print(f"Persisted events for approved request: {[e.event_type.value for e in ok_events]}")
        analytics = reopened.get_analytics()
        print(f"Audit Analytics: total_events={analytics.total_events}, unique_requests={analytics.unique_requests}, approved={analytics.approved_requests}, denied={analytics.denied_requests}")
    finally:
        adapter.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

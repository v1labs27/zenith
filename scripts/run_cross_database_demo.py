#!/usr/bin/env python3
"""Phase 09 CLI demonstration: Cross-database SQLite & PostgreSQL verification."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


def run_for_engine(cfg: DatabaseConfig, audit_db: Path, policy_file: Path) -> None:
    adapter = get_database_adapter(cfg)
    try:
        t0 = time.perf_counter()
        hc = adapter.health_check()
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        det = DetectionEngine(adapter).scan(sample_limit=25)
        cls_summary = ClassificationEngine().classify(det)
        catalog = ClassificationEngine().build_catalog(cls_summary)
        policy_cfg = PolicyLoader(policy_file).load()
        sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        audit = AuditEngine(repository=AuditRepository(db_path=audit_db))
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec, audit_engine=audit)

        user = UserContext(
            user_id="demo_support",
            role=Role.SUPPORT,
            auth_context_ref="local-dev-demo-only",
            authorized_databases=[schema.database_id],
        )
        resp, _ = svc.execute("SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 2", user)
        resp_bad, _ = svc.execute("DROP TABLE customers", user)
        elapsed = round(time.perf_counter() - t0, 4)

        print(f"=== {cfg.engine.value.upper()} ===")
        print(f"  Health:         {hc.healthy} ({hc.detail})")
        print(f"  Tables / Cols:  {schema.total_tables if hasattr(schema, 'total_tables') else len(schema.tables)} tables, {cls_summary.total_columns} cols")
        print(f"  PII_HIGH / FIN: {cls_summary.pii_high_count} / {cls_summary.financial_confidential_count}")
        print(f"  Approved Query: {resp.status} rows={resp.rows_returned} masking={resp.masking_action_counts} req_id={resp.request_id}")
        print(f"  Denied Query:   {resp_bad.status} code={resp_bad.error_code} req_id={resp_bad.request_id}")
        print(f"  Pipeline Time:  {elapsed}s")
    finally:
        adapter.disconnect()


def main() -> int:
    _load_dotenv(ROOT / ".env")
    os.environ.setdefault("PRIVORA_HMAC_KEY", "dev-only-ephemeral-hmac-key-32bytes!!")
    audit_db = ROOT / "data/metadata/privora_audit.db"
    policy_file = ROOT / "config/policy_rules.json"

    sqlite_cfg = DatabaseConfig(
        engine=DatabaseEngine.SQLITE,
        sqlite_path=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
    )
    pg_cfg = DatabaseConfig(
        engine=DatabaseEngine.POSTGRESQL,
        pg_host=os.getenv("PRIVORA_PG_HOST", "localhost"),
        pg_port=int(os.getenv("PRIVORA_PG_PORT", "5432")),
        pg_database=os.getenv("PRIVORA_PG_DATABASE", "privora_dev"),
        pg_user=os.getenv("PRIVORA_PG_USER", "privora_readonly"),
        pg_password=os.getenv("PRIVORA_PG_PASSWORD"),
    )

    run_for_engine(sqlite_cfg, audit_db, policy_file)
    run_for_engine(pg_cfg, audit_db, policy_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

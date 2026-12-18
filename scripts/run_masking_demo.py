#!/usr/bin/env python3
"""Phase 07 CLI demonstration (development-only role selector; no raw PII)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.adapters.registry import get_database_adapter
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
    ap = argparse.ArgumentParser(description="Run PRIVORA Phase 07 ProtectedQueryExecutionService demo.")
    ap.add_argument("--role", choices=[r.value for r in Role], default="Support")
    ap.add_argument(
        "--sql",
        default="SELECT c.cust_nm, c.mob_no, k.pan_no, k.aadhaar_no, a.account_no, a.curr_bal FROM customers c JOIN kyc_records k ON c.customer_id = k.customer_id JOIN accounts a ON c.customer_id = a.customer_id LIMIT 2",
    )
    ap.add_argument(
        "--db",
        type=Path,
        default=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
    )
    ap.add_argument("--catalog-db", type=Path, default=ROOT / "data/metadata/privora_catalog.db")
    ap.add_argument("--policy", type=Path, default=ROOT / "config/policy_rules.json")
    args = ap.parse_args()

    # Dev-only fallback key if PRIVORA_HMAC_KEY is not set in environment
    os.environ.setdefault("PRIVORA_HMAC_KEY", "dev-only-ephemeral-hmac-key-32bytes!!")

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=args.db)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=args.catalog_db).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(args.policy).load()
        policy_engine = PolicyEngine(config=policy_cfg, catalog=catalog)
        sec_engine = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=policy_engine)
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec_engine)

        user = UserContext(
            user_id=f"demo_{args.role.lower()}",
            role=Role(args.role),
            auth_context_ref="local-dev-demo-only",
            authorized_databases=[schema.database_id],
        )
        resp, audit = svc.execute(args.sql, user=user)
        print(f"Role (dev-only):   {resp.role}")
        print(f"Status:            {resp.status}")
        print(f"Rows Returned:     {resp.rows_returned}")
        print(f"Masking Counts:    {resp.masking_action_counts}")
        print(f"Elapsed (s):       {resp.elapsed_seconds}")
        if resp.status == "APPROVED":
            print("Protected Rows:")
            print(json.dumps(resp.rows, indent=2, default=str))
        else:
            print(f"Error: {resp.error_code} - {resp.error_reason}")
        print(f"Audit Decision:    {audit.access_decision} (event_id={audit.request_id})")
    finally:
        adapter.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

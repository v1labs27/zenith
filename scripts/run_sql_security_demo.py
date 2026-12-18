#!/usr/bin/env python3
"""Phase 06 CLI demonstration (development-only role selector; no raw banking records returned)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.adapters.registry import get_database_adapter
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.security.engine import SQLSecurityEngine


def main() -> int:
    ap = argparse.ArgumentParser(description="Run PRIVORA Phase 06 SQLSecurityEngine demo.")
    ap.add_argument("--role", choices=[r.value for r in Role], default="Support")
    ap.add_argument(
        "--sql",
        default="SELECT c.cust_nm, k.pan_no, a.curr_bal FROM customers c JOIN kyc_records k ON c.customer_id = k.customer_id JOIN accounts a ON c.customer_id = a.customer_id LIMIT 5",
    )
    ap.add_argument(
        "--db",
        type=Path,
        default=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
    )
    ap.add_argument("--catalog-db", type=Path, default=ROOT / "data/metadata/privora_catalog.db")
    ap.add_argument("--policy", type=Path, default=ROOT / "config/policy_rules.json")
    args = ap.parse_args()

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=args.db)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=args.catalog_db).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(args.policy).load()
        policy_engine = PolicyEngine(config=policy_cfg, catalog=catalog)
        sec_engine = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=policy_engine)

        user = UserContext(
            user_id=f"demo_{args.role.lower()}",
            role=Role(args.role),
            auth_context_ref="local-dev-demo-only",
            authorized_databases=[schema.database_id],
        )
        plan = sec_engine.validate_query(args.sql, user=user)
        print(f"Dialect:           {plan.dialect}")
        print(f"Trusted Demo Role: {plan.role}")
        print(f"Approved:          {plan.approved}")
        if plan.approved:
            print(f"Canonical SQL:     {plan.canonical_sql}")
            print(f"Resolved Tables:   {plan.resolved_tables}")
            print(f"Lineage Count:     {len(plan.lineage)}")
            print(f"Decisions:         {[(d.table_name + '.' + d.column_name, d.action.value) for d in plan.decisions]}")
            print(f"Limits:            max_rows={plan.limits.max_rows}, timeout_ms={plan.limits.query_timeout_ms}")
        else:
            print(f"Rejection Code:    {plan.rejection_code}")
            print(f"Rejection Reason:  {plan.rejection_reason}")
    finally:
        adapter.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

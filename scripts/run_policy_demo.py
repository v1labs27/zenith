#!/usr/bin/env python3
"""Phase 05 CLI demonstration (development-only role selector; not production auth)."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.repository import CatalogRepository
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext


def main() -> int:
    ap = argparse.ArgumentParser(description="Run PRIVORA Phase 05 PolicyEngine demo.")
    ap.add_argument("--role", choices=[r.value for r in Role], default="Support")
    ap.add_argument("--catalog-db", type=Path, default=ROOT / "data/metadata/privora_catalog.db")
    ap.add_argument("--policy", type=Path, default=ROOT / "config/policy_rules.json")
    args = ap.parse_args()

    items = CatalogRepository(db_path=args.catalog_db).load_all()
    catalog = SensitivityCatalog(classifications=items)
    config = PolicyLoader(args.policy).load()
    engine = PolicyEngine(config=config, catalog=catalog)

    db_id = items[0].database_id if items else "unknown"
    user = UserContext(
        user_id=f"demo_{args.role.lower()}",
        role=Role(args.role),
        auth_context_ref="local-dev-demo-only",
        authorized_databases=[db_id],
    )
    cols = [(c.table_name, c.column_name) for c in items]
    res = engine.evaluate(user=user, columns=cols, database_id=db_id)

    counts = Counter(d.action.value for d in res.decisions)
    print(f"Active Demo Role (dev-only): {res.role}")
    print(f"Database Identifier:         {db_id}")
    print(f"Policy Version:              {res.policy_version}")
    print(f"Catalog Version:             {res.catalog_version}")
    print(f"Evaluated Columns:           {len(res.decisions)}")
    for act in ("ALLOW", "REDACT", "PARTIAL", "HASH", "DENY"):
        print(f"  {act:8s}: {counts.get(act, 0)}")

    sample_cols = {
        ("kyc_records", "pan_no"),
        ("international_customers", "ssn"),
        ("cards", "CARD_NO"),
        ("accounts", "curr_bal"),
    }
    print("\nSample Decisions:")
    for d in res.decisions:
        if (d.table_name, d.column_name) in sample_cols:
            print(f"  {d.table_name}.{d.column_name} -> {d.action.value} ({d.reason})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Phase 04 CLI demonstration: Detection -> Classification -> SensitivityCatalog."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.adapters.registry import get_database_adapter
from backend.app.classification.engine import ClassificationEngine
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.detection.engine import DetectionEngine


def main() -> int:
    ap = argparse.ArgumentParser(description="Run PRIVORA Phase 04 ClassificationEngine.")
    ap.add_argument(
        "--db",
        type=Path,
        default=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
    )
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--catalog-db", type=Path, default=ROOT / "data/metadata/privora_catalog.db")
    ap.add_argument("--out", type=Path, default=ROOT / "docs/classification_report_sample.json")
    args = ap.parse_args()

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=args.db, sample_limit=args.limit)
    adapter = get_database_adapter(cfg)
    try:
        detection_report = DetectionEngine(adapter).scan(sample_limit=args.limit)
        repo = CatalogRepository(db_path=args.catalog_db)
        summary = ClassificationEngine(repository=repo).classify(detection_report)

        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(summary.model_dump_json(indent=2), encoding="utf-8")

        print(f"Database Engine:              {summary.engine}")
        print(f"Tables Discovered:            {summary.total_tables}")
        print(f"Columns Classified:           {summary.total_columns}")
        print(f"PII_HIGH Columns:             {summary.pii_high_count}")
        print(f"FINANCIAL_CONFIDENTIAL Cols:  {summary.financial_confidential_count}")
        print(f"NON_SENSITIVE_CANDIDATE Cols: {summary.non_sensitive_candidate_count}")
        print(f"UNKNOWN Columns:              {summary.unknown_count}")
        print(f"Review-Required Columns:      {summary.review_required_count}")
        print(f"Classification Time (s):      {summary.elapsed_seconds}")
        print(f"Catalog Version:              {summary.catalog_version}")
        print(f"Metadata Storage:             {args.catalog_db}")
        print("Note: Sensitivity tag counts may overlap when multiple tags apply to a column.")
    finally:
        adapter.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

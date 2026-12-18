#!/usr/bin/env python3
"""Minimal Phase 03 CLI demonstration for PRIVORA DetectionEngine."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.adapters.registry import get_database_adapter
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.detection.engine import DetectionEngine


def main() -> int:
    ap = argparse.ArgumentParser(description="Run PRIVORA Phase 03 DetectionEngine on SQLite.")
    ap.add_argument(
        "--db",
        type=Path,
        default=ROOT / "data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db",
    )
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=args.db, sample_limit=args.limit)
    adapter = get_database_adapter(cfg)
    try:
        report = DetectionEngine(adapter).scan(sample_limit=args.limit)
        payload = report.model_dump_json(indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(payload, encoding="utf-8")
            print(
                f"Scanned {report.total_tables} tables, {report.total_columns} columns, "
                f"{report.columns_with_findings} findings in {report.elapsed_seconds}s -> {args.out}"
            )
        else:
            print(payload)
    finally:
        adapter.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

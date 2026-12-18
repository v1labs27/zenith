"""Atomic SQLite metadata persistence for SensitivityCatalog (outside data/source/)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import List

from backend.app.classification.models import ColumnClassification

DEFAULT_METADATA_DB = Path("data/metadata/privora_catalog.db")


class CatalogRepository:
    """Persists sanitized sensitivity classifications in a separate SQLite metadata DB."""

    def __init__(self, db_path: Path = DEFAULT_METADATA_DB) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sensitivity_catalog (
                    qualified_name TEXT PRIMARY KEY,
                    database_id TEXT NOT NULL,
                    engine TEXT NOT NULL,
                    table_name TEXT NOT NULL,
                    column_name TEXT NOT NULL,
                    primary_sensitivity TEXT NOT NULL,
                    rule_version TEXT NOT NULL,
                    schema_fingerprint TEXT NOT NULL,
                    review_required INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_atomic(self, items: List[ColumnClassification]) -> None:
        """Atomically replace/upsert catalog entries; rolls back on any error."""
        conn = self._connect()
        try:
            conn.execute("BEGIN")
            for item in items:
                conn.execute(
                    """
                    INSERT INTO sensitivity_catalog (
                        qualified_name, database_id, engine, table_name, column_name,
                        primary_sensitivity, rule_version, schema_fingerprint,
                        review_required, status, payload_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(qualified_name) DO UPDATE SET
                        primary_sensitivity=excluded.primary_sensitivity,
                        rule_version=excluded.rule_version,
                        schema_fingerprint=excluded.schema_fingerprint,
                        review_required=excluded.review_required,
                        status=excluded.status,
                        payload_json=excluded.payload_json
                    """,
                    (
                        item.qualified_name,
                        item.database_id,
                        item.engine,
                        item.table_name,
                        item.column_name,
                        item.primary_sensitivity.value,
                        item.rule_version,
                        item.schema_fingerprint,
                        int(item.review_required),
                        item.status.value,
                        item.model_dump_json(),
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def load_all(self) -> List[ColumnClassification]:
        with self._connect() as conn:
            rows = conn.execute("SELECT payload_json FROM sensitivity_catalog ORDER BY qualified_name").fetchall()
        return [ColumnClassification.model_validate(json.loads(r[0])) for r in rows]

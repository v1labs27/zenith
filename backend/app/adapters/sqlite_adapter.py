"""Read-only SQLite database adapter with defense-in-depth protections."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List, Optional

from backend.app.adapters.base import BaseDatabaseAdapter
from backend.app.core.config import DatabaseConfig
from backend.app.schemas.database import (
    ColumnMetadata,
    ForeignKeyMetadata,
    HealthCheckResult,
    IndexMetadata,
    SampleRowsResult,
)


def _quote_ident(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


class SQLiteAdapter(BaseDatabaseAdapter):
    """Read-only SQLite adapter using URI mode=ro and defensive PRAGMAs."""

    def __init__(self, config: DatabaseConfig) -> None:
        super().__init__(config)
        self._conn: Optional[sqlite3.Connection] = None

    def _require_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self.connect()
        assert self._conn is not None
        return self._conn

    def _validate_table(self, table_name: str) -> str:
        tables = self.list_tables()
        if table_name not in tables:
            raise ValueError(f"Unknown or inaccessible table: {table_name!r}")
        return table_name

    def connect(self) -> None:
        if self._conn is not None:
            return
        if self.config.sqlite_path is None:
            raise ValueError("sqlite_path is not configured.")
        db_path = Path(self.config.sqlite_path).expanduser().resolve()
        if not db_path.is_file():
            raise FileNotFoundError(f"SQLite database file not found: {db_path}")

        uri = f"file:{db_path}?mode=ro"
        conn = sqlite3.connect(
            uri,
            uri=True,
            timeout=float(self.config.connect_timeout_seconds),
        )
        conn.row_factory = sqlite3.Row
        # Defense-in-depth read-only & extension hardening
        conn.execute("PRAGMA query_only = ON;")
        conn.execute("PRAGMA trusted_schema = OFF;")
        if hasattr(conn, "enable_load_extension"):
            conn.enable_load_extension(False)
        self._conn = conn

    def disconnect(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def health_check(self) -> HealthCheckResult:
        db_id = str(self.config.sqlite_path)
        try:
            conn = self._require_conn()
            conn.execute("SELECT 1").fetchone()
            return HealthCheckResult(
                healthy=True,
                engine="sqlite",
                database_id=db_id,
                detail="Read-only SQLite connection healthy.",
            )
        except Exception as exc:
            return HealthCheckResult(
                healthy=False,
                engine="sqlite",
                database_id=db_id,
                detail=f"SQLite health check failed: {type(exc).__name__}",
            )

    def list_tables(self) -> List[str]:
        conn = self._require_conn()
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return [str(r["name"]) for r in rows]

    def get_columns(self, table_name: str) -> List[ColumnMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        rows = conn.execute(f"PRAGMA table_info({_quote_ident(tbl)})").fetchall()
        return [
            ColumnMetadata(
                name=str(r["name"]),
                data_type=str(r["type"] or "UNKNOWN"),
                nullable=not bool(r["notnull"]),
                default_value=str(r["dflt_value"]) if r["dflt_value"] is not None else None,
                is_primary_key=bool(r["pk"]),
            )
            for r in rows
        ]

    def get_primary_keys(self, table_name: str) -> List[str]:
        return [c.name for c in self.get_columns(table_name) if c.is_primary_key]

    def get_foreign_keys(self, table_name: str) -> List[ForeignKeyMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        rows = conn.execute(f"PRAGMA foreign_key_list({_quote_ident(tbl)})").fetchall()
        return [
            ForeignKeyMetadata(
                column=str(r["from"]),
                referenced_table=str(r["table"]),
                referenced_column=str(r["to"]),
            )
            for r in rows
        ]

    def get_indexes(self, table_name: str) -> List[IndexMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        idx_rows = conn.execute(f"PRAGMA index_list({_quote_ident(tbl)})").fetchall()
        indexes: List[IndexMetadata] = []
        for idx in idx_rows:
            idx_name = str(idx["name"])
            info_rows = conn.execute(f"PRAGMA index_info({_quote_ident(idx_name)})").fetchall()
            cols = [str(ir["name"]) for ir in info_rows if ir["name"] is not None]
            indexes.append(
                IndexMetadata(
                    name=idx_name,
                    unique=bool(idx["unique"]),
                    columns=cols,
                )
            )
        return indexes

    def get_row_count(self, table_name: str) -> int:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        row = conn.execute(f"SELECT COUNT(*) AS cnt FROM {_quote_ident(tbl)}").fetchone()
        return int(row["cnt"]) if row is not None else 0

    def get_sample_rows(self, table_name: str, limit: int | None = None) -> SampleRowsResult:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        effective_limit = min(limit or self.config.sample_limit, 1000)
        if effective_limit < 1:
            raise ValueError("sample_limit must be >= 1")
        cur = conn.execute(f"SELECT * FROM {_quote_ident(tbl)} LIMIT ?", (effective_limit,))
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(r) for r in cur.fetchall()]
        return SampleRowsResult(
            table_name=tbl,
            columns=cols,
            rows=rows,
            sample_limit=effective_limit,
            returned_count=len(rows),
        )

    def execute_validated_sql(self, canonical_sql: str, max_rows: int) -> tuple[List[str], List[tuple]]:
        """Execute internally generated canonical SQL in read-only mode with bounded fetch."""
        conn = self._require_conn()
        cur = conn.execute(canonical_sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [tuple(r) for r in cur.fetchmany(max_rows)]
        return cols, rows

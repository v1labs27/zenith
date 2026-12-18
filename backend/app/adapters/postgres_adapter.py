"""Read-only PostgreSQL database adapter."""

from __future__ import annotations

from typing import Any, List, Optional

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


class PostgreSQLAdapter(BaseDatabaseAdapter):
    """Least-privilege read-only PostgreSQL adapter."""

    def __init__(self, config: DatabaseConfig) -> None:
        super().__init__(config)
        self._conn: Optional[Any] = None

    def _require_conn(self) -> Any:
        if self._conn is None:
            self.connect()
        return self._conn

    def _validate_table(self, table_name: str) -> str:
        if table_name not in self.list_tables():
            raise ValueError(f"Unknown or inaccessible table: {table_name!r}")
        return table_name

    def connect(self) -> None:
        if self._conn is not None:
            return
        import psycopg2

        conn = psycopg2.connect(
            host=self.config.pg_host,
            port=self.config.pg_port,
            dbname=self.config.pg_database,
            user=self.config.pg_user,
            password=self.config.pg_password,
            connect_timeout=self.config.connect_timeout_seconds,
            options=f"-c statement_timeout={self.config.query_timeout_ms} -c default_transaction_read_only=on",
        )
        conn.set_session(readonly=True, autocommit=False)
        self._conn = conn

    def disconnect(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def health_check(self) -> HealthCheckResult:
        db_id = f"{self.config.pg_host}:{self.config.pg_port}/{self.config.pg_database}"
        try:
            conn = self._require_conn()
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return HealthCheckResult(
                healthy=True,
                engine="postgresql",
                database_id=db_id,
                detail="Read-only PostgreSQL connection healthy.",
            )
        except Exception as exc:
            return HealthCheckResult(
                healthy=False,
                engine="postgresql",
                database_id=db_id,
                detail=f"PostgreSQL health check failed: {type(exc).__name__}",
            )

    def list_tables(self) -> List[str]:
        conn = self._require_conn()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
            )
            return [str(r[0]) for r in cur.fetchall()]

    def get_columns(self, table_name: str) -> List[ColumnMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        pks = set(self.get_primary_keys(tbl))
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position
                """,
                (tbl,),
            )
            return [
                ColumnMetadata(
                    name=str(r[0]),
                    data_type=str(r[1]),
                    nullable=(str(r[2]).upper() == "YES"),
                    default_value=str(r[3]) if r[3] is not None else None,
                    is_primary_key=(str(r[0]) in pks),
                )
                for r in cur.fetchall()
            ]

    def get_primary_keys(self, table_name: str) -> List[str]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                  ON tc.constraint_name = kcu.constraint_name
                 AND tc.table_schema = kcu.table_schema
                WHERE tc.constraint_type = 'PRIMARY KEY'
                  AND tc.table_schema = 'public'
                  AND tc.table_name = %s
                ORDER BY kcu.ordinal_position
                """,
                (tbl,),
            )
            return [str(r[0]) for r in cur.fetchall()]

    def get_foreign_keys(self, table_name: str) -> List[ForeignKeyMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT kcu.column_name, ccu.table_name, ccu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                  ON tc.constraint_name = kcu.constraint_name
                 AND tc.table_schema = kcu.table_schema
                JOIN information_schema.constraint_column_usage ccu
                  ON ccu.constraint_name = tc.constraint_name
                 AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                  AND tc.table_schema = 'public'
                  AND tc.table_name = %s
                """,
                (tbl,),
            )
            return [
                ForeignKeyMetadata(
                    column=str(r[0]),
                    referenced_table=str(r[1]),
                    referenced_column=str(r[2]),
                )
                for r in cur.fetchall()
            ]

    def get_indexes(self, table_name: str) -> List[IndexMetadata]:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT indexname, indexdef
                FROM pg_indexes
                WHERE schemaname = 'public' AND tablename = %s
                """,
                (tbl,),
            )
            return [
                IndexMetadata(
                    name=str(r[0]),
                    unique=("UNIQUE INDEX" in str(r[1]).upper()),
                    columns=[],
                )
                for r in cur.fetchall()
            ]

    def get_row_count(self, table_name: str) -> int:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {_quote_ident(tbl)}")
            row = cur.fetchone()
            return int(row[0]) if row else 0

    def get_sample_rows(self, table_name: str, limit: int | None = None) -> SampleRowsResult:
        conn = self._require_conn()
        tbl = self._validate_table(table_name)
        effective_limit = min(limit or self.config.sample_limit, 1000)
        if effective_limit < 1:
            raise ValueError("sample_limit must be >= 1")
        with conn.cursor() as cur:
            cur.execute(f"SELECT * FROM {_quote_ident(tbl)} LIMIT %s", (effective_limit,))
            cols = [d[0] for d in cur.description] if cur.description else []
            rows = [dict(zip(cols, r)) for r in cur.fetchall()]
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
        with conn.cursor() as cur:
            cur.execute(canonical_sql)
            cols = [d[0] for d in cur.description] if cur.description else []
            rows = [tuple(r) for r in cur.fetchmany(max_rows)]
        return cols, rows

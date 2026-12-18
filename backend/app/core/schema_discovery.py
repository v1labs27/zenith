"""Database-independent Schema Discovery Engine."""

from __future__ import annotations

from typing import List

from backend.app.adapters.base import BaseDatabaseAdapter
from backend.app.core.config import DatabaseEngine
from backend.app.schemas.database import DatabaseSchema, SampleRowsResult, TableSchema


class SchemaDiscoveryEngine:
    """Discovers normalized schema metadata and bounded samples via BaseDatabaseAdapter."""

    def __init__(self, adapter: BaseDatabaseAdapter) -> None:
        self.adapter = adapter

    def _database_id(self) -> str:
        cfg = self.adapter.config
        if cfg.engine == DatabaseEngine.SQLITE:
            return str(cfg.sqlite_path)
        return f"{cfg.pg_host}:{cfg.pg_port}/{cfg.pg_database}"

    def discover_schema(self) -> DatabaseSchema:
        """Discover all tables, columns, keys, indexes, and row counts."""
        self.adapter.connect()
        tables: List[TableSchema] = []
        for table_name in self.adapter.list_tables():
            tables.append(
                TableSchema(
                    name=table_name,
                    columns=self.adapter.get_columns(table_name),
                    primary_keys=self.adapter.get_primary_keys(table_name),
                    foreign_keys=self.adapter.get_foreign_keys(table_name),
                    indexes=self.adapter.get_indexes(table_name),
                    row_count=self.adapter.get_row_count(table_name),
                )
            )
        return DatabaseSchema(
            engine=self.adapter.config.engine.value,
            database_id=self._database_id(),
            tables=tables,
        )

    def get_bounded_samples(self, table_name: str, limit: int | None = None) -> SampleRowsResult:
        """Retrieve bounded sample rows for trusted backend classification only."""
        self.adapter.connect()
        return self.adapter.get_sample_rows(table_name, limit=limit)

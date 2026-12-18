"""Extensible database adapter registry."""

from __future__ import annotations

from typing import Dict, Type

from backend.app.adapters.base import BaseDatabaseAdapter
from backend.app.adapters.postgres_adapter import PostgreSQLAdapter
from backend.app.adapters.sqlite_adapter import SQLiteAdapter
from backend.app.core.config import DatabaseConfig, DatabaseEngine

_ADAPTER_REGISTRY: Dict[DatabaseEngine, Type[BaseDatabaseAdapter]] = {
    DatabaseEngine.SQLITE: SQLiteAdapter,
    DatabaseEngine.POSTGRESQL: PostgreSQLAdapter,
}


def get_database_adapter(config: DatabaseConfig) -> BaseDatabaseAdapter:
    """Instantiate the registered read-only adapter for the configured engine."""
    adapter_cls = _ADAPTER_REGISTRY.get(config.engine)
    if adapter_cls is None:
        raise NotImplementedError(
            f"Database engine {config.engine.value!r} is reserved for future implementation."
        )
    return adapter_cls(config)

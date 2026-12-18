"""Abstract base contract for read-only database adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from backend.app.core.config import DatabaseConfig
from backend.app.schemas.database import (
    ColumnMetadata,
    ForeignKeyMetadata,
    HealthCheckResult,
    IndexMetadata,
    SampleRowsResult,
)


class BaseDatabaseAdapter(ABC):
    """Unified read-only interface for database metadata and bounded sampling."""

    def __init__(self, config: DatabaseConfig) -> None:
        self.config = config

    @abstractmethod
    def connect(self) -> None:
        """Open a read-only connection to the configured database."""

    @abstractmethod
    def disconnect(self) -> None:
        """Close the active database connection safely."""

    @abstractmethod
    def health_check(self) -> HealthCheckResult:
        """Verify read-only connectivity."""

    @abstractmethod
    def list_tables(self) -> List[str]:
        """Return all user table names."""

    @abstractmethod
    def get_columns(self, table_name: str) -> List[ColumnMetadata]:
        """Return normalized column metadata for a table."""

    @abstractmethod
    def get_primary_keys(self, table_name: str) -> List[str]:
        """Return primary key column names for a table."""

    @abstractmethod
    def get_foreign_keys(self, table_name: str) -> List[ForeignKeyMetadata]:
        """Return foreign key relationships for a table."""

    @abstractmethod
    def get_indexes(self, table_name: str) -> List[IndexMetadata]:
        """Return index metadata for a table."""

    @abstractmethod
    def get_row_count(self, table_name: str) -> int:
        """Return exact row count for a validated table."""

    @abstractmethod
    def get_sample_rows(self, table_name: str, limit: int | None = None) -> SampleRowsResult:
        """Return bounded sample rows for a validated table."""

"""Shared Pydantic models for database metadata, schema discovery, and bounded samples."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ColumnMetadata(BaseModel):
    """Normalized column metadata across database engines."""

    name: str
    data_type: str
    nullable: bool
    default_value: Optional[str] = None
    is_primary_key: bool = False


class ForeignKeyMetadata(BaseModel):
    """Normalized foreign key relationship."""

    column: str
    referenced_table: str
    referenced_column: str


class IndexMetadata(BaseModel):
    """Normalized index metadata."""

    name: str
    unique: bool = False
    columns: List[str] = Field(default_factory=list)


class TableSchema(BaseModel):
    """Normalized schema and record count for a single table."""

    name: str
    columns: List[ColumnMetadata]
    primary_keys: List[str]
    foreign_keys: List[ForeignKeyMetadata] = Field(default_factory=list)
    indexes: List[IndexMetadata] = Field(default_factory=list)
    row_count: int = Field(ge=0)


class DatabaseSchema(BaseModel):
    """Normalized database-level schema discovery output."""

    engine: str
    database_id: str
    tables: List[TableSchema]


class SampleRowsResult(BaseModel):
    """Bounded sample rows returned for trusted backend classification only."""

    table_name: str
    columns: List[str]
    rows: List[Dict[str, Any]]
    sample_limit: int
    returned_count: int


class HealthCheckResult(BaseModel):
    """Database connection health check status."""

    healthy: bool
    engine: str
    database_id: str
    detail: str

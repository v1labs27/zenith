"""Typed SQL security models, error codes, limits, and ValidatedQueryPlan."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.policies.models import PolicyDecision


class SQLSecurityErrorCode(str, Enum):
    """Sanitized error codes for SQL security rejections."""

    INVALID_SQL = "INVALID_SQL"
    UNSUPPORTED_STATEMENT = "UNSUPPORTED_STATEMENT"
    MULTIPLE_STATEMENTS = "MULTIPLE_STATEMENTS"
    UNAUTHORIZED_ROLE = "UNAUTHORIZED_ROLE"
    UNAUTHORIZED_SCOPE = "UNAUTHORIZED_SCOPE"
    UNKNOWN_COLUMN = "UNKNOWN_COLUMN"
    AMBIGUOUS_COLUMN = "AMBIGUOUS_COLUMN"
    RESTRICTED_COLUMN_USAGE = "RESTRICTED_COLUMN_USAGE"
    UNSUPPORTED_FUNCTION = "UNSUPPORTED_FUNCTION"
    STALE_CATALOG = "STALE_CATALOG"
    POLICY_DENIAL = "POLICY_DENIAL"
    QUERY_LIMIT_EXCEEDED = "QUERY_LIMIT_EXCEEDED"


class QueryLimits(BaseModel):
    """Configurable resource and complexity limits."""

    max_sql_length: int = Field(default=4096, ge=1)
    max_selected_columns: int = Field(default=50, ge=1)
    max_joins: int = Field(default=5, ge=0)
    max_rows: int = Field(default=100, ge=1, le=1000)
    max_ast_nodes: int = Field(default=500, ge=10)
    query_timeout_ms: int = Field(default=5000, ge=100)


class ColumnLineage(BaseModel):
    """Resolved source-column lineage for an output or referenced column."""

    output_name: str
    source_table: str
    source_column: str
    qualified_name: str
    position: int = Field(ge=0)


class ColumnUsageContext(BaseModel):
    """How a source column is used in the query."""

    table_name: str
    column_name: str
    contexts: List[str] = Field(default_factory=list)  # PROJECTION, WHERE, JOIN, GROUP_BY, ORDER_BY, HAVING, AGGREGATE


class ValidatedQueryPlan(BaseModel):
    """Internal backend-only validated query plan (never client-submitted)."""

    request_id: str
    user_id: str
    role: str
    database_id: str
    dialect: str
    approved: bool
    canonical_sql: Optional[str] = None
    resolved_tables: List[str] = Field(default_factory=list)
    lineage: List[ColumnLineage] = Field(default_factory=list)
    usage_contexts: List[ColumnUsageContext] = Field(default_factory=list)
    decisions: List[PolicyDecision] = Field(default_factory=list)
    limits: QueryLimits
    policy_version: str
    catalog_version: str
    rejection_code: Optional[SQLSecurityErrorCode] = None
    rejection_reason: Optional[str] = None
    validated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

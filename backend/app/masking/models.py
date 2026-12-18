"""Protected response and sanitized audit event models (zero raw PII)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ProtectedQueryResponse(BaseModel):
    """Typed protected query response returned by ProtectedQueryExecutionService."""

    request_id: str
    role: str
    database_id: str
    status: str  # APPROVED | DENIED | ERROR
    columns: List[str] = Field(default_factory=list)
    rows: List[Dict[str, Any]] = Field(default_factory=list)
    rows_returned: int = Field(ge=0, default=0)
    total_protected_cells: int = Field(ge=0, default=0)
    masking_action_counts: Dict[str, int] = Field(default_factory=dict)
    policy_version: str
    catalog_version: str
    elapsed_seconds: float = Field(ge=0.0, default=0.0)
    error_code: Optional[str] = None
    error_reason: Optional[str] = None


class SanitizedAuditEvent(BaseModel):
    """Sanitized audit event prepared for Phase 08 persistence."""

    request_id: str
    user_id: str
    role: str
    database_id: str
    validation_status: str
    access_decision: str
    masking_action_counts: Dict[str, int] = Field(default_factory=dict)
    rows_returned: int = Field(ge=0, default=0)
    policy_version: str
    catalog_version: str
    elapsed_seconds: float = Field(ge=0.0, default=0.0)
    failure_reason: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

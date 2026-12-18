"""Validated Pydantic audit event and analytics models (zero raw PII)."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.audit.events import AuditEventType


class AuditEventRecord(BaseModel):
    """Persistent, privacy-preserving audit event."""

    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str
    event_type: AuditEventType
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: Optional[str] = None
    role: Optional[str] = None
    auth_context_type: str = "dev_demo"
    database_id: str
    database_engine: str = "sqlite"
    referenced_tables: List[str] = Field(default_factory=list)
    referenced_columns: List[str] = Field(default_factory=list)
    query_fingerprint: Optional[str] = None
    authorization_decision: Optional[str] = None
    execution_status: Optional[str] = None
    masking_action_counts: Dict[str, int] = Field(default_factory=dict)
    rows_returned: int = Field(ge=0, default=0)
    execution_duration_s: float = Field(ge=0.0, default=0.0)
    policy_version: Optional[str] = None
    catalog_version: Optional[str] = None
    error_code: Optional[str] = None
    event_schema_version: str = "1.0.0"


class AuditAnalyticsSummary(BaseModel):
    """Actual aggregated audit analytics differentiating events from unique requests."""

    total_events: int = Field(ge=0)
    unique_requests: int = Field(ge=0)
    approved_requests: int = Field(ge=0)
    denied_requests: int = Field(ge=0)
    failed_requests: int = Field(ge=0)
    incomplete_requests: int = Field(ge=0)
    masking_action_distribution: Dict[str, int] = Field(default_factory=dict)
    total_protected_cells: int = Field(ge=0)
    activity_by_role: Dict[str, int] = Field(default_factory=dict)
    frequently_accessed_tables: Dict[str, int] = Field(default_factory=dict)
    average_execution_duration_s: float = Field(ge=0.0)
    security_violation_count: int = Field(ge=0)

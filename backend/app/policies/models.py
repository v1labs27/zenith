"""Typed policy configuration and structured decision models (zero raw PII)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.classification.taxonomy import SensitivityTag
from backend.app.policies.actions import PolicyAction
from backend.app.policies.roles import Role
from backend.app.schemas.detection import InformationType


class PolicyRule(BaseModel):
    """Single declarative authorization/masking rule."""

    rule_id: str = Field(min_length=1)
    role: Role
    action: PolicyAction
    sensitivity_tag: Optional[SensitivityTag] = None
    info_type: Optional[InformationType] = None
    qualified_column: Optional[str] = None
    database_id: Optional[str] = None
    table_name: Optional[str] = None
    purpose: Optional[str] = None
    masking_params: Dict[str, Any] = Field(default_factory=dict)
    priority: int = Field(default=100, ge=0, le=1000)


class PolicyConfig(BaseModel):
    """Versioned policy configuration."""

    policy_version: str = Field(min_length=1)
    rules: List[PolicyRule] = Field(default_factory=list)


class PolicyDecision(BaseModel):
    """Structured authorization decision for a single column."""

    request_id: str
    user_id: str
    role: str
    database_id: str
    schema_name: Optional[str] = None
    table_name: str
    column_name: str
    sensitivity_tags: List[SensitivityTag] = Field(default_factory=list)
    info_type: InformationType = InformationType.UNKNOWN
    action: PolicyAction
    masking_params: Dict[str, Any] = Field(default_factory=dict)
    access_permitted: bool
    reason: str
    matched_rule_ids: List[str] = Field(default_factory=list)
    policy_version: str
    catalog_version: str
    review_required: bool = False
    decided_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PolicyEvaluationResult(BaseModel):
    """Aggregated policy evaluation result for a request."""

    request_id: str
    user_id: str
    role: str
    policy_version: str
    catalog_version: str
    decisions: List[PolicyDecision] = Field(default_factory=list)

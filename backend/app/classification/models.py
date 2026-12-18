"""Typed classification output models (zero raw PII)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from pydantic import BaseModel, Field

from backend.app.classification.taxonomy import (
    ClassificationStatus,
    EvidenceStrength,
    SensitivityTag,
)
from backend.app.schemas.detection import InformationType


class ColumnClassification(BaseModel):
    """Normalized sensitivity classification for a single database column."""

    database_id: str
    engine: str
    schema_name: Optional[str] = None
    table_name: str
    column_name: str
    qualified_name: str
    data_type: str
    primary_info_type: InformationType
    additional_info_types: List[InformationType] = Field(default_factory=list)
    primary_sensitivity: SensitivityTag
    sensitivity_tags: List[SensitivityTag]
    evidence_score: float = Field(ge=0.0, le=1.0)
    evidence_strength: EvidenceStrength
    explanation: str
    detection_methods: List[str] = Field(default_factory=list)
    review_required: bool = False
    status: ClassificationStatus = ClassificationStatus.CLASSIFIED
    rule_version: str = "1.0.0"
    detection_engine_version: str = "0.3.0"
    classification_engine_version: str = "0.4.0"
    schema_fingerprint: str
    classified_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DatabaseClassificationSummary(BaseModel):
    """Sanitized database-level classification summary."""

    database_id: str
    engine: str
    catalog_version: str
    rule_version: str = "1.0.0"
    total_tables: int = Field(ge=0)
    total_columns: int = Field(ge=0)
    pii_high_count: int = Field(ge=0)
    financial_confidential_count: int = Field(ge=0)
    non_sensitive_candidate_count: int = Field(ge=0)
    unknown_count: int = Field(ge=0)
    review_required_count: int = Field(ge=0)
    elapsed_seconds: float = Field(ge=0.0)
    classifications: List[ColumnClassification] = Field(default_factory=list)

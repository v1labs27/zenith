"""Deterministic column-level sensitivity classifier."""

from __future__ import annotations

import hashlib
from typing import List

from backend.app.classification.conflict_resolver import resolve_sensitivity_conflicts
from backend.app.classification.models import ColumnClassification
from backend.app.classification.rules import (
    INFO_TYPE_TO_TAGS,
    RULE_VERSION,
    evaluate_evidence_strength,
)
from backend.app.classification.taxonomy import SensitivityTag
from backend.app.schemas.detection import ColumnDetectionReport


def compute_schema_fingerprint(col: ColumnDetectionReport) -> str:
    """Compute a deterministic fingerprint for a column's schema definition."""
    raw = f"{col.database_id}|{col.table_name}|{col.column_name}|{col.data_type}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def classify_column(
    col: ColumnDetectionReport,
    engine: str,
    schema_name: str | None = None,
) -> ColumnClassification:
    """Classify a single ColumnDetectionReport deterministically."""
    candidate_tags: List[SensitivityTag] = []
    for info_type in col.candidate_types:
        for tag in INFO_TYPE_TO_TAGS.get(info_type, [SensitivityTag.UNKNOWN]):
            if tag not in candidate_tags:
                candidate_tags.append(tag)

    strength = evaluate_evidence_strength(col.evidence_score, col.non_null_count)
    primary, all_tags, review_required, status = resolve_sensitivity_conflicts(
        candidate_tags=candidate_tags,
        strength=strength,
        detection_review_required=col.review_required,
        conflicting_evidence=col.conflicting_evidence,
    )

    qualified = (
        f"{engine}://{col.database_id}/{schema_name or 'default'}.{col.table_name}.{col.column_name}"
    )

    return ColumnClassification(
        database_id=col.database_id,
        engine=engine,
        schema_name=schema_name,
        table_name=col.table_name,
        column_name=col.column_name,
        qualified_name=qualified,
        data_type=col.data_type,
        primary_info_type=col.primary_type,
        additional_info_types=[t for t in col.candidate_types if t != col.primary_type],
        primary_sensitivity=primary,
        sensitivity_tags=all_tags,
        evidence_score=col.evidence_score,
        evidence_strength=strength,
        explanation=col.safe_explanation,
        detection_methods=col.detection_methods,
        review_required=review_required,
        status=status,
        rule_version=RULE_VERSION,
        detection_engine_version=col.engine_version,
        schema_fingerprint=compute_schema_fingerprint(col),
    )

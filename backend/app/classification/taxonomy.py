"""Sensitivity taxonomy and classification status enums."""

from __future__ import annotations

from enum import Enum


class SensitivityTag(str, Enum):
    """Mandatory and internal sensitivity classifications."""

    PII_HIGH = "PII_HIGH"
    FINANCIAL_CONFIDENTIAL = "FINANCIAL_CONFIDENTIAL"
    NON_SENSITIVE_CANDIDATE = "NON_SENSITIVE_CANDIDATE"
    UNKNOWN = "UNKNOWN"


class EvidenceStrength(str, Enum):
    """Qualitative strength of heuristic detection evidence."""

    STRONG = "STRONG"
    MODERATE = "MODERATE"
    WEAK = "WEAK"
    INSUFFICIENT = "INSUFFICIENT"


class ClassificationStatus(str, Enum):
    """Lifecycle status of a column classification."""

    CLASSIFIED = "CLASSIFIED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    STALE = "STALE"

"""Configurable mapping rules from InformationType to SensitivityTag."""

from __future__ import annotations

from typing import Dict, List

from backend.app.classification.taxonomy import EvidenceStrength, SensitivityTag
from backend.app.schemas.detection import InformationType

RULE_VERSION = "1.0.0"

INFO_TYPE_TO_TAGS: Dict[InformationType, List[SensitivityTag]] = {
    InformationType.PERSONAL_NAME: [SensitivityTag.PII_HIGH],
    InformationType.PHONE_NUMBER: [SensitivityTag.PII_HIGH],
    InformationType.EMAIL_ADDRESS: [SensitivityTag.PII_HIGH],
    InformationType.AADHAAR_NUMBER: [SensitivityTag.PII_HIGH],
    InformationType.PAN_NUMBER: [SensitivityTag.PII_HIGH],
    InformationType.SSN: [SensitivityTag.PII_HIGH],
    InformationType.PASSPORT_NUMBER: [SensitivityTag.PII_HIGH],
    InformationType.DATE_OF_BIRTH: [SensitivityTag.PII_HIGH],
    InformationType.POSTAL_ADDRESS: [SensitivityTag.PII_HIGH],
    InformationType.CUSTOMER_IDENTIFIER: [SensitivityTag.PII_HIGH],
    InformationType.KYC_INFORMATION: [SensitivityTag.PII_HIGH],
    InformationType.EMBEDDED_PII: [SensitivityTag.PII_HIGH],
    InformationType.ACCOUNT_NUMBER: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.CARD_NUMBER: [SensitivityTag.PII_HIGH, SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.ACCOUNT_BALANCE: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.TRANSACTION_AMOUNT: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.INCOME: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.LOAN_AMOUNT: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.CREDIT_LIMIT: [SensitivityTag.FINANCIAL_CONFIDENTIAL],
    InformationType.UNKNOWN: [SensitivityTag.UNKNOWN],
}

# Precedence for primary_sensitivity when multiple tags apply
TAG_PRECEDENCE: List[SensitivityTag] = [
    SensitivityTag.PII_HIGH,
    SensitivityTag.FINANCIAL_CONFIDENTIAL,
    SensitivityTag.UNKNOWN,
    SensitivityTag.NON_SENSITIVE_CANDIDATE,
]


def evaluate_evidence_strength(score: float, non_null_count: int) -> EvidenceStrength:
    """Map heuristic evidence score and sample count to qualitative strength."""
    if non_null_count == 0 and score == 0.0:
        return EvidenceStrength.INSUFFICIENT
    if score >= 0.70:
        return EvidenceStrength.STRONG
    if score >= 0.45:
        return EvidenceStrength.MODERATE
    if score > 0.0:
        return EvidenceStrength.WEAK
    return EvidenceStrength.INSUFFICIENT

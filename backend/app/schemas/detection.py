"""Normalized sensitive information taxonomy and detection output models."""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class InformationType(str, Enum):
    """Normalized sensitive information-type taxonomy (distinct from sensitivity tags)."""

    PERSONAL_NAME = "PERSONAL_NAME"
    PHONE_NUMBER = "PHONE_NUMBER"
    EMAIL_ADDRESS = "EMAIL_ADDRESS"
    AADHAAR_NUMBER = "AADHAAR_NUMBER"
    PAN_NUMBER = "PAN_NUMBER"
    SSN = "SSN"
    PASSPORT_NUMBER = "PASSPORT_NUMBER"
    DATE_OF_BIRTH = "DATE_OF_BIRTH"
    POSTAL_ADDRESS = "POSTAL_ADDRESS"
    CUSTOMER_IDENTIFIER = "CUSTOMER_IDENTIFIER"
    ACCOUNT_NUMBER = "ACCOUNT_NUMBER"
    CARD_NUMBER = "CARD_NUMBER"
    ACCOUNT_BALANCE = "ACCOUNT_BALANCE"
    TRANSACTION_AMOUNT = "TRANSACTION_AMOUNT"
    INCOME = "INCOME"
    LOAN_AMOUNT = "LOAN_AMOUNT"
    CREDIT_LIMIT = "CREDIT_LIMIT"
    KYC_INFORMATION = "KYC_INFORMATION"
    EMBEDDED_PII = "EMBEDDED_PII"
    UNKNOWN = "UNKNOWN"


class EvidenceItem(BaseModel):
    """Single piece of supporting or conflicting detection evidence (no raw PII)."""

    detector_name: str
    method: str
    information_type: InformationType
    weight: float = Field(ge=-1.0, le=1.0)
    summary: str
    is_conflicting: bool = False


class ValidationSummary(BaseModel):
    """Checksum and structural validation counts."""

    validator_name: str
    checked_count: int = Field(ge=0)
    valid_count: int = Field(ge=0)
    invalid_count: int = Field(ge=0)


class ColumnDetectionReport(BaseModel):
    """Sanitized column-level detection output (zero raw sample values)."""

    database_id: str
    table_name: str
    column_name: str
    data_type: str
    candidate_types: List[InformationType]
    primary_type: InformationType
    detection_methods: List[str]
    sample_count: int = Field(ge=0)
    non_null_count: int = Field(ge=0)
    pattern_match_counts: Dict[str, int] = Field(default_factory=dict)
    validation_results: List[ValidationSummary] = Field(default_factory=list)
    evidence_score: float = Field(ge=0.0, le=1.0)
    safe_explanation: str
    conflicting_evidence: List[str] = Field(default_factory=list)
    review_required: bool = False
    engine_version: str = "0.3.0"


class DatabaseDetectionReport(BaseModel):
    """Database-level detection summary."""

    database_id: str
    engine: str
    engine_version: str = "0.3.0"
    total_tables: int = Field(ge=0)
    total_columns: int = Field(ge=0)
    columns_with_findings: int = Field(ge=0)
    review_required_count: int = Field(ge=0)
    elapsed_seconds: float = Field(ge=0.0)
    columns: List[ColumnDetectionReport] = Field(default_factory=list)

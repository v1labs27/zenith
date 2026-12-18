"""Metadata-based sensitive data detector using normalized column names and types."""

from __future__ import annotations

import re
from typing import Dict, List, Set

from backend.app.detection.base import DetectionContext, DetectorOutput
from backend.app.schemas.detection import EvidenceItem, InformationType

_ALIAS_MAP: Dict[InformationType, Set[str]] = {
    InformationType.PERSONAL_NAME: {
        "cust_nm", "customer_name", "full_name", "name", "pita_nm", "father_name",
        "nominee_nm", "name_on_card", "cardholder_name",
    },
    InformationType.PHONE_NUMBER: {
        "mob_no", "mobile", "phone", "alt_mob", "us_phone", "branch_phone", "contact_no",
    },
    InformationType.EMAIL_ADDRESS: {
        "email", "emailid", "email_id", "branch_email",
    },
    InformationType.AADHAAR_NUMBER: {"aadhaar", "aadhaar_no", "uidai"},
    InformationType.PAN_NUMBER: {"pan", "pan_no", "pan_number"},
    InformationType.SSN: {"ssn", "social_security_no"},
    InformationType.PASSPORT_NUMBER: {"passport", "passport_no"},
    InformationType.DATE_OF_BIRTH: {"dob", "dob_dt", "birth_date", "date_of_birth"},
    InformationType.POSTAL_ADDRESS: {
        "addr", "addr_line1", "addr_line2", "us_addr", "address", "pincode", "us_zip",
    },
    InformationType.CUSTOMER_IDENTIFIER: {"customer_id", "cust_id"},
    InformationType.ACCOUNT_NUMBER: {"account_no", "acct_no", "linked_acct"},
    InformationType.CARD_NUMBER: {"card_no", "card_number", "pan_card"},
    InformationType.KYC_INFORMATION: {"kyc_meta", "ovd_type", "kyc_id"},
}


def normalize_column_name(name: str) -> str:
    """Normalize case and separators for metadata matching."""
    return re.sub(r"[\s\-]+", "_", name.strip().lower())


class MetadataDetector:
    """Detects candidate information types from normalized column metadata."""

    name = "metadata_detector"
    method = "metadata"

    def analyze(self, ctx: DetectionContext) -> DetectorOutput:
        norm = normalize_column_name(ctx.column.name)
        evidence: List[EvidenceItem] = []

        for info_type, aliases in _ALIAS_MAP.items():
            if norm in aliases or any(alias in norm for alias in aliases if len(alias) >= 4):
                evidence.append(
                    EvidenceItem(
                        detector_name=self.name,
                        method=self.method,
                        information_type=info_type,
                        weight=0.45,
                        summary=f"Column name '{ctx.column.name}' matches {info_type.value} metadata alias.",
                    )
                )
        return DetectorOutput(evidence=evidence, pattern_match_counts={}, validations=[])

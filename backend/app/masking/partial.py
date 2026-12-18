"""Information-type-specific partial masking strategies."""

from __future__ import annotations

import re
from typing import Any, Dict

from backend.app.masking.redaction import REDACTION_MARKER
from backend.app.schemas.detection import InformationType


def partial_mask_value(
    value: Any,
    info_type: InformationType,
    params: Dict[str, Any] | None = None,
) -> Any:
    """Apply information-type-specific partial masking; never reveals full value."""
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return REDACTION_MARKER

    if info_type == InformationType.AADHAAR_NUMBER:
        digits = re.sub(r"\D", "", s)
        return f"XXXX-XXXX-{digits[-4:]}" if len(digits) >= 8 else REDACTION_MARKER

    if info_type == InformationType.CARD_NUMBER:
        digits = re.sub(r"\D", "", s)
        return f"XXXX-XXXX-XXXX-{digits[-4:]}" if len(digits) >= 8 else REDACTION_MARKER

    if info_type == InformationType.PHONE_NUMBER:
        digits = re.sub(r"\D", "", s)
        return f"{'X' * max(4, len(digits) - 4)}{digits[-4:]}" if len(digits) >= 7 else REDACTION_MARKER

    if info_type == InformationType.ACCOUNT_NUMBER:
        return f"{'X' * max(4, len(s) - 4)}{s[-4:]}" if len(s) >= 6 else REDACTION_MARKER

    if info_type == InformationType.PAN_NUMBER:
        return f"XXXXX{s[-5:]}" if len(s) == 10 else REDACTION_MARKER

    if info_type == InformationType.EMAIL_ADDRESS:
        if "@" in s:
            local, domain = s.split("@", 1)
            if len(local) >= 2 and "." in domain:
                return f"{local[0]}***@{domain}"
        return REDACTION_MARKER

    if info_type == InformationType.PERSONAL_NAME:
        parts = s.split()
        if len(parts) >= 2:
            return " ".join(f"{p[0]}***" for p in parts if p)
        return f"{s[0]}***" if len(s) > 1 else REDACTION_MARKER

    # Generic safe fallback for other types: never reveal full string
    if len(s) <= 4:
        return REDACTION_MARKER
    return f"{s[:1]}***{s[-2:]}" if len(s) > 6 else REDACTION_MARKER

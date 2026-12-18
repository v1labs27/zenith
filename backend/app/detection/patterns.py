"""Safe, compiled regular expressions for structured sensitive data detection."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Optional

from backend.app.detection.validators import (
    luhn_check,
    pan_format_check,
    ssn_format_check,
    verhoeff_check,
)
from backend.app.schemas.detection import InformationType

MAX_INPUT_LEN = 2048


@dataclass(frozen=True)
class PatternSpec:
    """Compiled regex pattern with optional validator."""

    name: str
    info_type: InformationType
    regex: re.Pattern[str]
    validator: Optional[Callable[[str], bool]] = None


COMPILED_PATTERNS: tuple[PatternSpec, ...] = (
    PatternSpec(
        name="AADHAAR",
        info_type=InformationType.AADHAAR_NUMBER,
        regex=re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"),
        validator=verhoeff_check,
    ),
    PatternSpec(
        name="PAN",
        info_type=InformationType.PAN_NUMBER,
        regex=re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
        validator=pan_format_check,
    ),
    PatternSpec(
        name="SSN",
        info_type=InformationType.SSN,
        regex=re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        validator=ssn_format_check,
    ),
    PatternSpec(
        name="CARD_NO",
        info_type=InformationType.CARD_NUMBER,
        regex=re.compile(r"\b(?:\d[\s-]?){13,19}\b"),
        validator=luhn_check,
    ),
    PatternSpec(
        name="EMAIL",
        info_type=InformationType.EMAIL_ADDRESS,
        regex=re.compile(r"\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,128}\.[A-Za-z]{2,12}\b"),
    ),
    PatternSpec(
        name="PHONE_IN",
        info_type=InformationType.PHONE_NUMBER,
        regex=re.compile(r"(?:\+91[\s-]?)?[6-9]\d{9}\b"),
    ),
    PatternSpec(
        name="PHONE_US",
        info_type=InformationType.PHONE_NUMBER,
        regex=re.compile(r"\+1\s*\(\d{3}\)\s*\d{3}-\d{4}"),
    ),
    PatternSpec(
        name="DOB_ISO",
        info_type=InformationType.DATE_OF_BIRTH,
        regex=re.compile(r"\b(?:19|20)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b"),
    ),
)

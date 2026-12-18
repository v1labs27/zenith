"""Deterministic structural and checksum validation algorithms."""

from __future__ import annotations

import re

_D_TABLE = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]

_P_TABLE = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]

_PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
_SSN_RE = re.compile(r"^\d{3}-\d{2}-\d{4}$")


def luhn_check(value: str) -> bool:
    """Validate 13-19 digit payment card candidate using Luhn checksum."""
    digits = [int(c) for c in value if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    total = 0
    for idx, d in enumerate(reversed(digits)):
        if idx % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def verhoeff_check(value: str) -> bool:
    """Validate 12-digit Aadhaar candidate using Verhoeff checksum."""
    digits = re.sub(r"\D", "", value or "")
    if len(digits) != 12 or digits[0] in {"0", "1"}:
        return False
    c = 0
    for i, ch in enumerate(reversed(digits)):
        c = _D_TABLE[c][_P_TABLE[i % 8][int(ch)]]
    return c == 0


def pan_format_check(value: str) -> bool:
    """Validate Indian PAN 10-character structural format."""
    return bool(_PAN_RE.match((value or "").strip().upper()))


def ssn_format_check(value: str) -> bool:
    """Validate US SSN XXX-XX-XXXX structural format."""
    return bool(_SSN_RE.match((value or "").strip()))

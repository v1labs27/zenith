"""Dialect-aware safe SQL function allowlist."""

from __future__ import annotations

from typing import Set

SAFE_FUNCTIONS: Set[str] = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "COALESCE",
    "LOWER",
    "UPPER",
    "LENGTH",
    "TRIM",
}


def is_safe_function(func_name: str) -> bool:
    """Return True only if the SQL function is explicitly allowlisted."""
    return func_name.strip().upper() in SAFE_FUNCTIONS

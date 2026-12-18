"""Allowlist-based sanitization and literal-free query fingerprinting."""

from __future__ import annotations

import hashlib
import re

_CONTROL_CHARS = re.compile(r"[\r\n\t\x00-\x1f\x7f]+")


def sanitize_log_field(value: str | None, max_len: int = 128) -> str:
    """Strip control/newline characters and bound length to prevent log injection."""
    if not value:
        return ""
    cleaned = _CONTROL_CHARS.sub(" ", str(value)).strip()
    return cleaned[:max_len]


def compute_query_fingerprint(canonical_sql: str | None) -> str | None:
    """Compute a SHA-256 fingerprint of canonical SQL (never stores raw SQL)."""
    if not canonical_sql:
        return None
    return hashlib.sha256(canonical_sql.encode("utf-8")).hexdigest()[:16]

"""Complete value redaction."""

from __future__ import annotations

from typing import Any

REDACTION_MARKER = "[REDACTED]"


def redact_value(value: Any, marker: str = REDACTION_MARKER) -> Any:
    """Conceal any non-null value without revealing length or format."""
    if value is None:
        return None
    return marker

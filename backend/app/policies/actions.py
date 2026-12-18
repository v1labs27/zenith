"""Policy action taxonomy (Phase 05 core actions + reserved future actions)."""

from __future__ import annotations

from enum import Enum
from typing import Set


class PolicyAction(str, Enum):
    """Core authorization & masking actions."""

    ALLOW = "ALLOW"
    REDACT = "REDACT"
    PARTIAL = "PARTIAL"
    HASH = "HASH"
    DENY = "DENY"

    # Reserved for future phases (must fail securely in Phase 05)
    TOKENIZE = "TOKENIZE"
    BUCKET = "BUCKET"
    YEAR_ONLY = "YEAR_ONLY"
    GENERALIZE = "GENERALIZE"


SUPPORTED_ACTIONS: Set[PolicyAction] = {
    PolicyAction.ALLOW,
    PolicyAction.REDACT,
    PolicyAction.PARTIAL,
    PolicyAction.HASH,
    PolicyAction.DENY,
}

RESERVED_ACTIONS: Set[PolicyAction] = {
    PolicyAction.TOKENIZE,
    PolicyAction.BUCKET,
    PolicyAction.YEAR_ONLY,
    PolicyAction.GENERALIZE,
}

"""Validated masking action registry."""

from __future__ import annotations

from typing import Any, Dict

from backend.app.masking.hashing import hmac_sha256_value, load_hmac_key
from backend.app.masking.partial import partial_mask_value
from backend.app.masking.redaction import redact_value
from backend.app.policies.actions import PolicyAction
from backend.app.schemas.detection import InformationType


def apply_masking_action(
    value: Any,
    action: PolicyAction,
    info_type: InformationType,
    domain: str,
    params: Dict[str, Any] | None = None,
) -> Any:
    """Apply a validated PolicyAction; unsupported actions fail securely."""
    if action == PolicyAction.ALLOW:
        return value
    if action == PolicyAction.REDACT:
        return redact_value(value)
    if action == PolicyAction.PARTIAL:
        return partial_mask_value(value, info_type=info_type, params=params)
    if action == PolicyAction.HASH:
        key = load_hmac_key()
        return hmac_sha256_value(value, key=key, domain=domain)
    raise ValueError(f"Unsupported or denied masking action: {action.value!r}")

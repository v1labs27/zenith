"""Policy configuration validator."""

from __future__ import annotations

from typing import Set

from backend.app.policies.actions import PolicyAction, SUPPORTED_ACTIONS
from backend.app.policies.models import PolicyConfig


def validate_policy_config(config: PolicyConfig) -> None:
    """Validate policy rules, actions, parameters, and duplicate rule IDs."""
    seen_ids: Set[str] = set()
    for rule in config.rules:
        if rule.rule_id in seen_ids:
            raise ValueError(f"Duplicate rule_id detected: {rule.rule_id!r}")
        seen_ids.add(rule.rule_id)

        if rule.action not in SUPPORTED_ACTIONS:
            raise ValueError(
                f"Unsupported or reserved action {rule.action.value!r} in rule {rule.rule_id!r}"
            )

        if rule.action == PolicyAction.PARTIAL and not rule.masking_params.get("strategy"):
            raise ValueError(
                f"PARTIAL action in rule {rule.rule_id!r} requires masking_params['strategy']"
            )

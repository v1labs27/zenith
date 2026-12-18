"""Deterministic policy conflict resolution."""

from __future__ import annotations

from typing import List, Tuple

from backend.app.policies.actions import PolicyAction
from backend.app.policies.models import PolicyRule

_RESTRICTIVENESS = {
    PolicyAction.DENY: 5,
    PolicyAction.REDACT: 4,
    PolicyAction.HASH: 3,
    PolicyAction.PARTIAL: 2,
    PolicyAction.ALLOW: 1,
}


def resolve_matched_rules(rules: List[PolicyRule]) -> Tuple[PolicyAction, dict, List[str], str]:
    """Resolve matching rules by priority, then restrictiveness."""
    if not rules:
        return PolicyAction.DENY, {}, [], "No matching policy rule; default DENY."

    # Explicit DENY always wins
    deny_rules = [r for r in rules if r.action == PolicyAction.DENY]
    if deny_rules:
        return (
            PolicyAction.DENY,
            {},
            [r.rule_id for r in deny_rules],
            "Explicit DENY rule matched.",
        )

    max_prio = max(r.priority for r in rules)
    top_rules = [r for r in rules if r.priority == max_prio]
    actions = {r.action for r in top_rules}

    if PolicyAction.HASH in actions and PolicyAction.PARTIAL in actions:
        return (
            PolicyAction.REDACT,
            {},
            [r.rule_id for r in top_rules],
            "Conflicting HASH and PARTIAL rules at equal priority; resolved conservatively to REDACT.",
        )

    chosen = max(top_rules, key=lambda r: _RESTRICTIVENESS.get(r.action, 0))
    return (
        chosen.action,
        dict(chosen.masking_params),
        [r.rule_id for r in top_rules],
        f"Matched rule '{chosen.rule_id}' (priority={chosen.priority}).",
    )

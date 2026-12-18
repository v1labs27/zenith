"""Rule matching and single-column policy evaluation."""

from __future__ import annotations

from typing import List, Optional

from backend.app.classification.models import ColumnClassification
from backend.app.classification.taxonomy import ClassificationStatus, SensitivityTag
from backend.app.policies.actions import PolicyAction
from backend.app.policies.conflict_resolver import resolve_matched_rules
from backend.app.policies.models import PolicyConfig, PolicyDecision, PolicyRule
from backend.app.policies.roles import UserContext
from backend.app.schemas.detection import InformationType


def _rule_matches(rule: PolicyRule, user: UserContext, col: ColumnClassification) -> bool:
    if rule.role != user.role:
        return False
    if rule.qualified_column and rule.qualified_column != col.qualified_name:
        return False
    if rule.database_id and rule.database_id != col.database_id:
        return False
    if rule.table_name and rule.table_name != col.table_name:
        return False
    if rule.purpose and rule.purpose != user.authorized_purpose:
        return False
    if rule.info_type and rule.info_type != col.primary_info_type:
        return False
    if rule.sensitivity_tag and rule.sensitivity_tag not in col.sensitivity_tags:
        return False
    return True


def evaluate_column(
    request_id: str,
    user: UserContext,
    col: Optional[ColumnClassification],
    table_name: str,
    column_name: str,
    database_id: str,
    config: PolicyConfig,
    catalog_version: str,
) -> PolicyDecision:
    """Evaluate authorization and masking action for a single column."""
    base_kwargs = dict(
        request_id=request_id,
        user_id=user.user_id,
        role=user.role.value,
        database_id=database_id,
        table_name=table_name,
        column_name=column_name,
        policy_version=config.policy_version,
        catalog_version=catalog_version,
    )

    if not user.is_trusted:
        return PolicyDecision(
            **base_kwargs,
            action=PolicyAction.DENY,
            access_permitted=False,
            reason="Untrusted UserContext rejected.",
        )

    if user.authorized_databases and database_id not in user.authorized_databases:
        return PolicyDecision(
            **base_kwargs,
            action=PolicyAction.DENY,
            access_permitted=False,
            reason=f"Database {database_id!r} is outside user's authorized scope.",
        )

    if col is None:
        return PolicyDecision(
            **base_kwargs,
            action=PolicyAction.DENY,
            access_permitted=False,
            reason="Missing classification in SensitivityCatalog; fail-closed DENY.",
            review_required=True,
        )

    if col.status == ClassificationStatus.STALE:
        return PolicyDecision(
            **base_kwargs,
            schema_name=col.schema_name,
            sensitivity_tags=col.sensitivity_tags,
            info_type=col.primary_info_type,
            action=PolicyAction.DENY,
            access_permitted=False,
            reason="Stale classification in SensitivityCatalog; fail-closed DENY.",
            review_required=True,
        )

    if col.primary_sensitivity == SensitivityTag.UNKNOWN:
        return PolicyDecision(
            **base_kwargs,
            schema_name=col.schema_name,
            sensitivity_tags=col.sensitivity_tags,
            info_type=col.primary_info_type,
            action=PolicyAction.DENY,
            access_permitted=False,
            reason="UNKNOWN sensitivity classification; fail-closed DENY.",
            review_required=True,
        )

    matched = [r for r in config.rules if _rule_matches(r, user, col)]
    action, params, matched_ids, reason = resolve_matched_rules(matched)
    permitted = action != PolicyAction.DENY

    return PolicyDecision(
        **base_kwargs,
        schema_name=col.schema_name,
        sensitivity_tags=col.sensitivity_tags,
        info_type=col.primary_info_type,
        action=action,
        masking_params=params,
        access_permitted=permitted,
        reason=reason,
        matched_rule_ids=matched_ids,
        review_required=col.review_required,
    )

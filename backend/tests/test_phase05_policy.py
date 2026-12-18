"""Phase 05 RBAC and PolicyEngine security & functional tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.models import ColumnClassification
from backend.app.classification.taxonomy import (
    ClassificationStatus,
    EvidenceStrength,
    SensitivityTag,
)
from backend.app.policies.actions import PolicyAction
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.models import PolicyConfig, PolicyRule
from backend.app.policies.roles import Role, UserContext
from backend.app.policies.validator import validate_policy_config
from backend.app.schemas.detection import InformationType


def _col(
    table: str,
    col: str,
    tags: list[SensitivityTag],
    info: InformationType,
    status: ClassificationStatus = ClassificationStatus.CLASSIFIED,
) -> ColumnClassification:
    return ColumnClassification(
        database_id="db1",
        engine="sqlite",
        table_name=table,
        column_name=col,
        qualified_name=f"sqlite://db1/default.{table}.{col}",
        data_type="TEXT",
        primary_info_type=info,
        primary_sensitivity=tags[0],
        sensitivity_tags=tags,
        evidence_score=0.8,
        evidence_strength=EvidenceStrength.STRONG,
        explanation="test",
        status=status,
        schema_fingerprint="fp1",
    )


def test_role_based_decisions_and_fail_closed():
    cfg = PolicyLoader(Path("config/policy_rules.json")).load()
    catalog = SensitivityCatalog(
        [
            _col("kyc_records", "pan_no", [SensitivityTag.PII_HIGH], InformationType.PAN_NUMBER),
            _col("international_customers", "ssn", [SensitivityTag.PII_HIGH], InformationType.SSN),
            _col("cards", "CARD_NO", [SensitivityTag.PII_HIGH, SensitivityTag.FINANCIAL_CONFIDENTIAL], InformationType.CARD_NUMBER),
            _col("accounts", "curr_bal", [SensitivityTag.FINANCIAL_CONFIDENTIAL], InformationType.ACCOUNT_BALANCE),
            _col("t", "unknown_col", [SensitivityTag.UNKNOWN], InformationType.UNKNOWN),
            _col("t", "stale_col", [SensitivityTag.PII_HIGH], InformationType.PAN_NUMBER, status=ClassificationStatus.STALE),
        ]
    )
    engine = PolicyEngine(cfg, catalog)

    support = UserContext(user_id="u1", role=Role.SUPPORT, auth_context_ref="ref1", authorized_databases=["db1"])
    res_sup = engine.evaluate(
        support,
        [
            ("kyc_records", "pan_no"),
            ("international_customers", "ssn"),
            ("t", "unknown_col"),
            ("t", "stale_col"),
            ("t", "missing_col"),
        ],
        database_id="db1",
    )
    actions = {d.column_name: d.action for d in res_sup.decisions}
    assert actions["pan_no"] == PolicyAction.PARTIAL
    assert actions["ssn"] == PolicyAction.REDACT
    assert actions["unknown_col"] == PolicyAction.DENY
    assert actions["stale_col"] == PolicyAction.DENY
    assert actions["missing_col"] == PolicyAction.DENY

    analyst = UserContext(user_id="u2", role=Role.ANALYST, auth_context_ref="ref2", authorized_databases=["db1"])
    res_ana = engine.evaluate(analyst, [("cards", "CARD_NO"), ("accounts", "curr_bal")], database_id="db1")
    ana_actions = {d.column_name: d.action for d in res_ana.decisions}
    assert ana_actions["CARD_NO"] == PolicyAction.HASH
    assert ana_actions["curr_bal"] == PolicyAction.REDACT


def test_untrusted_user_and_unauthorized_db_denied():
    cfg = PolicyLoader(Path("config/policy_rules.json")).load()
    catalog = SensitivityCatalog([_col("accounts", "curr_bal", [SensitivityTag.FINANCIAL_CONFIDENTIAL], InformationType.ACCOUNT_BALANCE)])
    engine = PolicyEngine(cfg, catalog)

    untrusted = UserContext(user_id="u3", role=Role.ADMIN, auth_context_ref="ref3", is_trusted=False)
    res = engine.evaluate(untrusted, [("accounts", "curr_bal")], database_id="db1")
    assert res.decisions[0].action == PolicyAction.DENY

    wrong_db = UserContext(user_id="u4", role=Role.ADMIN, auth_context_ref="ref4", authorized_databases=["other_db"])
    res2 = engine.evaluate(wrong_db, [("accounts", "curr_bal")], database_id="db1")
    assert res2.decisions[0].action == PolicyAction.DENY


def test_invalid_policy_and_reserved_actions_rejected(tmp_path: Path):
    bad_cfg = PolicyConfig(
        policy_version="1.0.0",
        rules=[PolicyRule(rule_id="r1", role=Role.ANALYST, action=PolicyAction.TOKENIZE)],
    )
    with pytest.raises(ValueError):
        validate_policy_config(bad_cfg)

    with pytest.raises(ValueError):
        Role("SuperHacker")

    p = tmp_path / "policy.json"
    p.write_text(json.dumps({"policy_version": "1.0.0", "rules": []}), encoding="utf-8")
    loader = PolicyLoader(p)
    loader.load()
    p.write_text("{invalid json", encoding="utf-8")
    with pytest.raises(Exception):
        loader.reload()
    assert loader.active_config is not None

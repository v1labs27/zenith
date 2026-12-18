"""Phase 07 DynamicMaskingEngine and ProtectedQueryExecutionService tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.adapters.registry import get_database_adapter
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.repository import CatalogRepository
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.core.execution_service import ProtectedQueryExecutionService
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.masking.hashing import hmac_sha256_value, load_hmac_key
from backend.app.masking.partial import partial_mask_value
from backend.app.masking.redaction import REDACTION_MARKER, redact_value
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.schemas.detection import InformationType
from backend.app.security.engine import SQLSecurityEngine

OFFICIAL_DB = Path("/Users/bandaruvinay/ZEN_2k26/data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db")
CATALOG_DB = Path("/Users/bandaruvinay/ZEN_2k26/data/metadata/privora_catalog.db")


def test_redaction_and_partial_masking():
    assert redact_value("secret") == REDACTION_MARKER
    assert redact_value(None) is None
    assert partial_mask_value("2511 2909 9946", InformationType.AADHAAR_NUMBER) == "XXXX-XXXX-9946"
    assert partial_mask_value("4111222233334444", InformationType.CARD_NUMBER) == "XXXX-XXXX-XXXX-4444"
    assert partial_mask_value("ABCDE1234F", InformationType.PAN_NUMBER) == "XXXXX1234F"
    assert partial_mask_value("alice@example.com", InformationType.EMAIL_ADDRESS) == "a***@example.com"
    assert partial_mask_value("short", InformationType.PAN_NUMBER) == REDACTION_MARKER


def test_hmac_key_validation_and_domain_separation(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("PRIVORA_HMAC_KEY", raising=False)
    with pytest.raises(ValueError):
        load_hmac_key()

    monkeypatch.setenv("PRIVORA_HMAC_KEY", "changeme")
    with pytest.raises(ValueError):
        load_hmac_key()

    monkeypatch.setenv("PRIVORA_HMAC_KEY", "unit-test-strong-hmac-key-32bytes!!")
    key = load_hmac_key()
    h1 = hmac_sha256_value("1234567890", key=key, domain="db.accounts.account_no")
    h2 = hmac_sha256_value("1234567890", key=key, domain="db.cards.CARD_NO")
    assert h1.startswith("HMAC_v1_")
    assert h1 != h2


def test_protected_execution_on_official_sqlite(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("PRIVORA_HMAC_KEY", "unit-test-strong-hmac-key-32bytes!!")
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_DB)
    adapter = get_database_adapter(cfg)
    try:
        schema = SchemaDiscoveryEngine(adapter).discover_schema()
        items = CatalogRepository(db_path=CATALOG_DB).load_all()
        catalog = SensitivityCatalog(classifications=items)
        policy_cfg = PolicyLoader(Path("config/policy_rules.json")).load()
        sec = SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(policy_cfg, catalog))
        svc = ProtectedQueryExecutionService(adapter=adapter, security_engine=sec)

        sql = "SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 2"
        sup = UserContext(user_id="s1", role=Role.SUPPORT, auth_context_ref="ref", authorized_databases=[schema.database_id])
        resp_sup, audit_sup = svc.execute(sql, sup)
        assert resp_sup.status == "APPROVED"
        assert resp_sup.rows_returned == 2
        assert resp_sup.masking_action_counts == {"PARTIAL": 4}
        assert audit_sup.access_decision == "ALLOW_MASKED"

        ana = UserContext(user_id="a1", role=Role.ANALYST, auth_context_ref="ref", authorized_databases=[schema.database_id])
        resp_ana, _ = svc.execute(sql, ana)
        assert resp_ana.status == "APPROVED"
        assert resp_ana.masking_action_counts == {"REDACT": 4}
        assert resp_ana.rows[0]["pan_no"] == REDACTION_MARKER

        # Denied query never executes
        resp_bad, audit_bad = svc.execute("DROP TABLE customers", ana)
        assert resp_bad.status == "DENIED"
        assert audit_bad.access_decision == "DENY"
    finally:
        adapter.disconnect()

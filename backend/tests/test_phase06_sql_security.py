"""Phase 06 SQL Security Engine functional and adversarial tests."""

from __future__ import annotations

from pathlib import Path

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.models import ColumnClassification
from backend.app.classification.taxonomy import EvidenceStrength, SensitivityTag
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.loader import PolicyLoader
from backend.app.policies.roles import Role, UserContext
from backend.app.schemas.database import ColumnMetadata, DatabaseSchema, TableSchema
from backend.app.schemas.detection import InformationType
from backend.app.security.engine import SQLSecurityEngine
from backend.app.security.models import QueryLimits, SQLSecurityErrorCode


def _setup_engine(dialect: str = "sqlite") -> SQLSecurityEngine:
    schema = DatabaseSchema(
        engine=dialect,
        database_id="test_db",
        tables=[
            TableSchema(
                name="customers",
                columns=[
                    ColumnMetadata(name="customer_id", data_type="TEXT", nullable=False, is_primary_key=True),
                    ColumnMetadata(name="cust_nm", data_type="TEXT", nullable=False),
                ],
                primary_keys=["customer_id"],
                row_count=10,
            ),
            TableSchema(
                name="accounts",
                columns=[
                    ColumnMetadata(name="account_no", data_type="TEXT", nullable=False, is_primary_key=True),
                    ColumnMetadata(name="customer_id", data_type="TEXT", nullable=False),
                    ColumnMetadata(name="curr_bal", data_type="DECIMAL", nullable=False),
                ],
                primary_keys=["account_no"],
                row_count=10,
            ),
        ],
    )
    catalog = SensitivityCatalog(
        [
            ColumnClassification(
                database_id="test_db", engine=dialect, table_name="customers", column_name="customer_id",
                qualified_name=f"{dialect}://test_db/default.customers.customer_id", data_type="TEXT",
                primary_info_type=InformationType.CUSTOMER_IDENTIFIER, primary_sensitivity=SensitivityTag.PII_HIGH,
                sensitivity_tags=[SensitivityTag.PII_HIGH], evidence_score=0.9,
                evidence_strength=EvidenceStrength.STRONG, explanation="id", schema_fingerprint="fp1",
            ),
            ColumnClassification(
                database_id="test_db", engine=dialect, table_name="customers", column_name="cust_nm",
                qualified_name=f"{dialect}://test_db/default.customers.cust_nm", data_type="TEXT",
                primary_info_type=InformationType.PERSONAL_NAME, primary_sensitivity=SensitivityTag.PII_HIGH,
                sensitivity_tags=[SensitivityTag.PII_HIGH], evidence_score=0.9,
                evidence_strength=EvidenceStrength.STRONG, explanation="name", schema_fingerprint="fp2",
            ),
            ColumnClassification(
                database_id="test_db", engine=dialect, table_name="accounts", column_name="curr_bal",
                qualified_name=f"{dialect}://test_db/default.accounts.curr_bal", data_type="DECIMAL",
                primary_info_type=InformationType.ACCOUNT_BALANCE, primary_sensitivity=SensitivityTag.FINANCIAL_CONFIDENTIAL,
                sensitivity_tags=[SensitivityTag.FINANCIAL_CONFIDENTIAL], evidence_score=0.9,
                evidence_strength=EvidenceStrength.STRONG, explanation="bal", schema_fingerprint="fp3",
            ),
        ]
    )
    cfg = PolicyLoader(Path("config/policy_rules.json")).load()
    return SQLSecurityEngine(schema=schema, catalog=catalog, policy_engine=PolicyEngine(cfg, catalog), limits=QueryLimits(max_rows=50))


def test_valid_select_and_canonical_limit():
    eng = _setup_engine("sqlite")
    user = UserContext(user_id="u1", role=Role.ADMIN, auth_context_ref="ref", authorized_databases=["test_db"])
    plan = eng.validate_query("SELECT cust_nm FROM customers WHERE cust_nm = 'x'", user)
    # cust_nm is PII_HIGH -> PARTIAL for Admin, so using it in WHERE is rejected!
    assert plan.approved is False
    assert plan.rejection_code == SQLSecurityErrorCode.RESTRICTED_COLUMN_USAGE

    plan2 = eng.validate_query("SELECT cust_nm FROM customers", user)
    assert plan2.approved is True
    assert "LIMIT 50" in (plan2.canonical_sql or "")


def test_reject_writes_multiple_statements_and_unsafe_functions():
    eng = _setup_engine("sqlite")
    user = UserContext(user_id="u1", role=Role.ADMIN, auth_context_ref="ref", authorized_databases=["test_db"])

    for bad_sql, expected_code in [
        ("DROP TABLE customers", SQLSecurityErrorCode.UNSUPPORTED_STATEMENT),
        ("SELECT cust_nm FROM customers; SELECT 1", SQLSecurityErrorCode.MULTIPLE_STATEMENTS),
        ("SELECT load_extension('evil') FROM customers", SQLSecurityErrorCode.UNSUPPORTED_FUNCTION),
        ("SELECT unknown_col FROM customers", SQLSecurityErrorCode.UNKNOWN_COLUMN),
    ]:
        plan = eng.validate_query(bad_sql, user)
        assert plan.approved is False
        assert plan.rejection_code == expected_code


def test_postgres_dialect_parsing():
    eng = _setup_engine("postgresql")
    user = UserContext(user_id="u1", role=Role.ADMIN, auth_context_ref="ref", authorized_databases=["test_db"])
    plan = eng.validate_query("SELECT curr_bal FROM accounts WHERE curr_bal > 100", user)
    assert plan.approved is True
    assert plan.dialect == "postgresql"

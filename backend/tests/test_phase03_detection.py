"""Phase 03 deterministic sensitive data detection tests."""

from __future__ import annotations

from pathlib import Path

from backend.app.adapters.registry import get_database_adapter
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.detection.base import DetectionContext, DetectorOutput
from backend.app.detection.engine import DetectionEngine
from backend.app.detection.metadata_detector import normalize_column_name
from backend.app.detection.registry import DetectorRegistry
from backend.app.detection.validators import luhn_check, pan_format_check, verhoeff_check
from backend.app.schemas.database import ColumnMetadata, TableSchema
from backend.app.schemas.detection import EvidenceItem, InformationType

OFFICIAL_SQLITE_DB = Path(
    "/Users/bandaruvinay/ZEN_2k26/data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db"
)


def test_metadata_normalization():
    assert normalize_column_name("CUST_NM") == "cust_nm"
    assert normalize_column_name("  pan-no ") == "pan_no"


def test_validators():
    assert luhn_check("4111111111111111") is True
    assert luhn_check("4111111111111112") is False
    assert verhoeff_check("234567890124") is True
    assert verhoeff_check("251129099946") is False
    assert pan_format_check("ABCDE1234F") is True
    assert pan_format_check("INVALID123") is False


def test_detector_registry_extensibility():
    class DummyAIDetector:
        name = "dummy_ai"
        method = "ai_stub"

        def analyze(self, ctx: DetectionContext) -> DetectorOutput:
            return DetectorOutput(
                evidence=[
                    EvidenceItem(
                        detector_name=self.name,
                        method=self.method,
                        information_type=InformationType.KYC_INFORMATION,
                        weight=0.5,
                        summary="Stub evidence",
                    )
                ],
                pattern_match_counts={},
                validations=[],
            )

    reg = DetectorRegistry()
    initial = len(reg.detectors)
    reg.register(DummyAIDetector())
    assert len(reg.detectors) == initial + 1


def test_detection_engine_on_official_sqlite():
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_SQLITE_DB, sample_limit=25)
    adapter = get_database_adapter(cfg)
    try:
        report = DetectionEngine(adapter).scan(sample_limit=25)
        assert report.total_tables == 9
        assert report.total_columns > 100
        assert report.columns_with_findings > 20

        by_key = {(c.table_name, c.column_name): c for c in report.columns}
        assert by_key[("kyc_records", "pan_no")].primary_type == InformationType.PAN_NUMBER
        assert by_key[("kyc_records", "aadhaar_no")].primary_type == InformationType.AADHAAR_NUMBER
        assert by_key[("international_customers", "ssn")].primary_type == InformationType.SSN
        assert by_key[("accounts", "curr_bal")].primary_type == InformationType.ACCOUNT_BALANCE
        assert by_key[("loan_applications", "col_7")].primary_type == InformationType.PAN_NUMBER

        # Ensure no raw PII leaks in serialized report
        serialized = report.model_dump_json()
        assert "ABCDE1234F" not in serialized
    finally:
        adapter.disconnect()

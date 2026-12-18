"""Phase 04 sensitivity classification and catalog persistence tests."""

from __future__ import annotations

from pathlib import Path

from backend.app.adapters.registry import get_database_adapter
from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.engine import ClassificationEngine
from backend.app.classification.repository import CatalogRepository
from backend.app.classification.taxonomy import ClassificationStatus, SensitivityTag
from backend.app.core.config import DatabaseConfig, DatabaseEngine
from backend.app.detection.engine import DetectionEngine
from backend.app.schemas.detection import ColumnDetectionReport, InformationType

OFFICIAL_SQLITE_DB = Path(
    "/Users/bandaruvinay/ZEN_2k26/data/source/B1_Smart_Data_Masking_PII/sql/sqlite/saffron_bank.db"
)


def test_classification_pipeline_on_official_sqlite(tmp_path: Path):
    cfg = DatabaseConfig(engine=DatabaseEngine.SQLITE, sqlite_path=OFFICIAL_SQLITE_DB, sample_limit=25)
    adapter = get_database_adapter(cfg)
    catalog_db = tmp_path / "catalog.db"
    try:
        det_report = DetectionEngine(adapter).scan(sample_limit=25)
        repo = CatalogRepository(db_path=catalog_db)
        engine = ClassificationEngine(repository=repo)
        summary = engine.classify(det_report)

        assert summary.total_tables == 9
        assert summary.total_columns == 120
        assert summary.pii_high_count > 10
        assert summary.financial_confidential_count > 5

        catalog = engine.build_catalog(summary)
        pan = catalog.find_column("kyc_records", "pan_no")
        assert pan is not None
        assert pan.primary_sensitivity == SensitivityTag.PII_HIGH

        card = catalog.find_column("cards", "CARD_NO")
        assert card is not None
        assert SensitivityTag.PII_HIGH in card.sensitivity_tags
        assert SensitivityTag.FINANCIAL_CONFIDENTIAL in card.sensitivity_tags

        # Persistence & duplicate prevention
        engine.classify(det_report)
        reloaded = repo.load_all()
        assert len(reloaded) == 120

        # Stale detection
        stale = catalog.mark_stale_if_schema_changed({pan.qualified_name: "changed_fp"})
        assert stale == 1
        assert pan.status == ClassificationStatus.STALE
    finally:
        adapter.disconnect()


def test_unknown_and_weak_evidence_require_review():
    col = ColumnDetectionReport(
        database_id="test_db",
        table_name="t",
        column_name="mystery",
        data_type="TEXT",
        candidate_types=[InformationType.UNKNOWN],
        primary_type=InformationType.UNKNOWN,
        detection_methods=[],
        sample_count=10,
        non_null_count=0,
        evidence_score=0.0,
        safe_explanation="No matches",
        review_required=True,
    )
    from backend.app.classification.classifier import classify_column

    res = classify_column(col, engine="sqlite")
    assert res.primary_sensitivity == SensitivityTag.UNKNOWN
    assert res.review_required is True
    assert res.status == ClassificationStatus.REVIEW_REQUIRED

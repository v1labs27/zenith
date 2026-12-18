"""ClassificationEngine orchestrating detection-to-catalog classification."""

from __future__ import annotations

import time
from typing import List

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.classification.classifier import classify_column
from backend.app.classification.models import ColumnClassification, DatabaseClassificationSummary
from backend.app.classification.repository import CatalogRepository
from backend.app.classification.rules import RULE_VERSION
from backend.app.classification.taxonomy import SensitivityTag
from backend.app.schemas.detection import DatabaseDetectionReport


class ClassificationEngine:
    """Consumes DatabaseDetectionReport and produces persisted SensitivityCatalog."""

    def __init__(
        self,
        repository: CatalogRepository | None = None,
        catalog_version: str = "1.0.0",
    ) -> None:
        self.repository = repository
        self.catalog_version = catalog_version

    def classify(self, report: DatabaseDetectionReport) -> DatabaseClassificationSummary:
        start = time.perf_counter()
        classifications: List[ColumnClassification] = [
            classify_column(col, engine=report.engine) for col in report.columns
        ]

        if self.repository is not None:
            self.repository.save_atomic(classifications)

        elapsed = round(time.perf_counter() - start, 4)

        pii_high = sum(1 for c in classifications if SensitivityTag.PII_HIGH in c.sensitivity_tags)
        fin_conf = sum(
            1 for c in classifications if SensitivityTag.FINANCIAL_CONFIDENTIAL in c.sensitivity_tags
        )
        non_sens = sum(
            1 for c in classifications if SensitivityTag.NON_SENSITIVE_CANDIDATE in c.sensitivity_tags
        )
        unknown = sum(1 for c in classifications if SensitivityTag.UNKNOWN in c.sensitivity_tags)
        review_cnt = sum(1 for c in classifications if c.review_required)

        return DatabaseClassificationSummary(
            database_id=report.database_id,
            engine=report.engine,
            catalog_version=self.catalog_version,
            rule_version=RULE_VERSION,
            total_tables=report.total_tables,
            total_columns=len(classifications),
            pii_high_count=pii_high,
            financial_confidential_count=fin_conf,
            non_sensitive_candidate_count=non_sens,
            unknown_count=unknown,
            review_required_count=review_cnt,
            elapsed_seconds=elapsed,
            classifications=classifications,
        )

    def build_catalog(self, summary: DatabaseClassificationSummary) -> SensitivityCatalog:
        return SensitivityCatalog(
            classifications=summary.classifications,
            catalog_version=summary.catalog_version,
        )

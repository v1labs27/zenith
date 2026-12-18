"""Database-independent sensitive data DetectionEngine."""

from __future__ import annotations

import time
from typing import Dict, List

from backend.app.adapters.base import BaseDatabaseAdapter
from backend.app.core.schema_discovery import SchemaDiscoveryEngine
from backend.app.detection.base import DetectionContext
from backend.app.detection.evidence_scorer import aggregate_evidence
from backend.app.detection.registry import DetectorRegistry
from backend.app.schemas.detection import (
    ColumnDetectionReport,
    DatabaseDetectionReport,
    EvidenceItem,
    InformationType,
    ValidationSummary,
)


class DetectionEngine:
    """Orchestrates schema discovery, bounded sampling, and deterministic detectors."""

    def __init__(
        self,
        adapter: BaseDatabaseAdapter,
        registry: DetectorRegistry | None = None,
    ) -> None:
        self.adapter = adapter
        self.discovery = SchemaDiscoveryEngine(adapter)
        self.registry = registry or DetectorRegistry()

    def scan(self, sample_limit: int | None = None) -> DatabaseDetectionReport:
        start = time.perf_counter()
        schema = self.discovery.discover_schema()
        column_reports: List[ColumnDetectionReport] = []

        for table in schema.tables:
            samples = self.discovery.get_bounded_samples(table.name, limit=sample_limit)
            col_values: Dict[str, List[object]] = {
                col.name: [row.get(col.name) for row in samples.rows]
                for col in table.columns
            }

            for col in table.columns:
                values = col_values.get(col.name, [])
                non_null_count = sum(1 for v in values if v is not None and str(v).strip() != "")
                ctx = DetectionContext(
                    database_id=schema.database_id,
                    table=table,
                    column=col,
                    sample_values=values,
                )

                all_evidence: List[EvidenceItem] = []
                all_patterns: Dict[str, int] = {}
                all_validations: List[ValidationSummary] = []
                methods: List[str] = []

                for detector in self.registry.detectors:
                    out = detector.analyze(ctx)
                    if out.evidence:
                        methods.append(detector.method)
                        all_evidence.extend(out.evidence)
                    for k, v in out.pattern_match_counts.items():
                        all_patterns[k] = all_patterns.get(k, 0) + v
                    all_validations.extend(out.validations)

                primary, candidates, score, conflicts, review, explanation = aggregate_evidence(
                    all_evidence, all_validations, non_null_count
                )

                column_reports.append(
                    ColumnDetectionReport(
                        database_id=schema.database_id,
                        table_name=table.name,
                        column_name=col.name,
                        data_type=col.data_type,
                        candidate_types=candidates,
                        primary_type=primary,
                        detection_methods=sorted(set(methods)),
                        sample_count=len(values),
                        non_null_count=non_null_count,
                        pattern_match_counts=all_patterns,
                        validation_results=all_validations,
                        evidence_score=score,
                        safe_explanation=explanation,
                        conflicting_evidence=conflicts,
                        review_required=review,
                    )
                )

        elapsed = round(time.perf_counter() - start, 4)
        findings = sum(1 for c in column_reports if c.primary_type != InformationType.UNKNOWN)
        review_cnt = sum(1 for c in column_reports if c.review_required)

        return DatabaseDetectionReport(
            database_id=schema.database_id,
            engine=schema.engine,
            total_tables=len(schema.tables),
            total_columns=len(column_reports),
            columns_with_findings=findings,
            review_required_count=review_cnt,
            elapsed_seconds=elapsed,
            columns=column_reports,
        )

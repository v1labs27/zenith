"""Extensible detector interfaces for deterministic and future AI detectors."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Protocol, Sequence

from backend.app.schemas.database import ColumnMetadata, TableSchema
from backend.app.schemas.detection import EvidenceItem, ValidationSummary


@dataclass(frozen=True)
class DetectionContext:
    """Bounded context passed to each detector for a single column."""

    database_id: str
    table: TableSchema
    column: ColumnMetadata
    sample_values: Sequence[Any]


@dataclass(frozen=True)
class DetectorOutput:
    """Structured output returned by any detector."""

    evidence: List[EvidenceItem]
    pattern_match_counts: dict[str, int]
    validations: List[ValidationSummary]


class BaseDetector(Protocol):
    """Protocol implemented by all deterministic and future AI detectors."""

    name: str
    method: str

    def analyze(self, ctx: DetectionContext) -> DetectorOutput:
        ...

"""Extensible detector registry supporting deterministic and future AI detectors."""

from __future__ import annotations

from typing import List

from backend.app.detection.base import BaseDetector
from backend.app.detection.context_detector import FinancialContextDetector
from backend.app.detection.metadata_detector import MetadataDetector
from backend.app.detection.regex_detector import RegexValueDetector
from backend.app.detection.text_detector import FreeTextDetector


class DetectorRegistry:
    """Registry of active detectors."""

    def __init__(self, detectors: List[BaseDetector] | None = None) -> None:
        self._detectors: List[BaseDetector] = (
            list(detectors)
            if detectors is not None
            else [
                MetadataDetector(),
                RegexValueDetector(),
                FinancialContextDetector(),
                FreeTextDetector(),
            ]
        )

    def register(self, detector: BaseDetector) -> None:
        """Register an additional deterministic or future AI detector."""
        self._detectors.append(detector)

    @property
    def detectors(self) -> List[BaseDetector]:
        return list(self._detectors)

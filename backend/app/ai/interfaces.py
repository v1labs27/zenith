"""Extensible, dependency-free interfaces for future AI integration.

These protocols and data structures define the contract between PRIVORA's
deterministic core security engine and future AI/ML components without
introducing any AI library dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Protocol, Sequence


class DetectionMethod(str, Enum):
    """Supported detection and classification paradigms."""

    REGEX = "regex"
    RULE = "rule"
    ML = "ml"
    SEMANTIC = "semantic"
    HYBRID = "hybrid"


@dataclass(frozen=True)
class Evidence:
    """Supporting evidence for a detection or classification decision."""

    source: str
    snippet: str | None = None
    location: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ClassificationResult:
    """Structured classification output accommodating deterministic and AI signals."""

    label: str
    confidence: float
    detection_method: DetectionMethod
    evidence: Sequence[Evidence] = field(default_factory=tuple)
    model_id: str | None = None
    explanation: str | None = None


@dataclass(frozen=True)
class AIFeatureFlags:
    """Independent feature flags for future AI capabilities (all disabled in Phase 00)."""

    ai_classification_enabled: bool = False
    ai_risk_scoring_enabled: bool = False
    ai_anomaly_detection_enabled: bool = False
    ai_policy_recommendations_enabled: bool = False
    ai_ner_enabled: bool = False
    external_ai_transmission_authorized: bool = False


class Detector(Protocol):
    """Extensible interface for deterministic, ML, semantic, or hybrid detectors."""

    def detect(self, content: str, context: Mapping[str, Any] | None = None) -> Sequence[ClassificationResult]:
        ...


class RiskScorer(Protocol):
    """Extension point for future AI-assisted risk scoring."""

    def score(self, subject: Mapping[str, Any]) -> float:
        ...


class AnomalyDetector(Protocol):
    """Extension point for future AI-assisted anomaly detection."""

    def evaluate(self, event: Mapping[str, Any]) -> ClassificationResult | None:
        ...


class PolicyRecommender(Protocol):
    """Extension point for future intelligent policy recommendations."""

    def recommend(self, context: Mapping[str, Any]) -> Sequence[str]:
        ...


class NERExtractor(Protocol):
    """Extension point for future Named Entity Recognition (NER)."""

    def extract(self, text: str) -> Sequence[ClassificationResult]:
        ...

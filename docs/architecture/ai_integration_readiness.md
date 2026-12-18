# PRIVORA Architecture — Future AI Integration Readiness (Phase 00)

## 1. Purpose

This document defines the architectural foundation for incorporating Artificial Intelligence (AI) and Machine Learning (ML) into PRIVORA in future phases, while keeping Phase 00 strictly deterministic, dependency-free, and secure.

## 2. Separation of Concerns

PRIVORA maintains a strict boundary between:

- **Deterministic Core Security Engine** (`backend/app/core/` — planned): Owns authentication, authorization, SQL validation, masking policies, and deterministic regex/rule-based detection. All mandatory security functionality operates independently of AI.
- **Future AI Intelligence Engine** (`backend/app/ai/` — reserved): Optional, isolated package for future ML, semantic analysis, NER, risk scoring, anomaly detection, and policy recommendations.

## 3. Extensible Interfaces & Hybrid Detection

Defined in `backend/app/ai/interfaces.py` using pure Python `Protocol` and `dataclass` types (zero external dependencies):

- **`Detector`**: Unified interface supporting `DetectionMethod.REGEX`, `RULE`, `ML`, `SEMANTIC`, and `HYBRID`.
- **`ClassificationResult`**: Structured output capturing `label`, `confidence`, `detection_method`, `evidence` (`Evidence`), `model_id`, and `explanation`.
- **Reserved Extension Points**:
  - `RiskScorer` — future risk scoring
  - `AnomalyDetector` — future anomaly detection
  - `PolicyRecommender` — future intelligent policy recommendations
  - `NERExtractor` — future Named Entity Recognition (NER)

## 4. Security, Privacy & Fail-Closed Guarantees

1. **Non-Bypassable Controls**: AI components cannot bypass authentication, authorization, SQL validation, or masking policies.
2. **Fail-Closed Behavior**: If any future AI component fails, times out, or is disabled, the system falls back to deterministic core controls without compromising data confidentiality or access-control enforcement.
3. **Sensitive Data Protection**: Raw sensitive banking information must never be transmitted to external AI services without explicit authorization (`external_ai_transmission_authorized`) and appropriate privacy controls.
4. **Model-Agnostic & Provider-Independent**: Interfaces do not couple to any specific vendor, model, or runtime.
5. **Independent Feature Flags**: `AIFeatureFlags` allows each AI capability to be enabled or disabled independently (all `False` in Phase 00).

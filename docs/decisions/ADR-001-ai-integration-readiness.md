# ADR-001: Future AI Integration Readiness (Phase 00)

- **Status**: Accepted
- **Date**: 2026-12-19
- **Phase**: Phase 00 (Foundation)

## Context

PRIVORA will eventually incorporate AI/ML capabilities (hybrid detection, risk scoring, anomaly detection, intelligent policy recommendations, NER). However, Phase 00 must not install AI libraries, download models, configure external AI services, or implement AI features.

## Decision

1. **Reserve `backend/app/ai/`** as an optional package with zero AI dependencies.
2. **Define pure-Python interfaces** in `backend/app/ai/interfaces.py` (`Detector`, `ClassificationResult`, `Evidence`, `DetectionMethod`, `AIFeatureFlags`, `RiskScorer`, `AnomalyDetector`, `PolicyRecommender`, `NERExtractor`).
3. **Enforce deterministic-first security**: All mandatory security controls (auth, authorization, SQL validation, masking) remain in the deterministic core and operate independently of AI.
4. **Enforce fail-closed & privacy-by-design**: AI failures must not weaken confidentiality or access control, and raw sensitive banking data must not be sent to external AI services without explicit authorization and privacy controls.
5. **Gate all future AI capabilities** behind independent feature flags (`AIFeatureFlags`), all disabled by default.

## Consequences

- Zero AI dependency bloat or complexity in Phase 00.
- Clean, model-agnostic, provider-independent extension points ready for future phases.

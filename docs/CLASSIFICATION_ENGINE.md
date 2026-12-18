# PRIVORA — Phase 04 Sensitivity Classification Engine (`backend/app/classification/`)

## Architecture & Workflow

1. `ClassificationEngine.classify(report)` (`engine.py`) consumes `DatabaseDetectionReport` from Phase 03.
2. `classify_column()` (`classifier.py`) maps `candidate_types` to `SensitivityTag`s via `INFO_TYPE_TO_TAGS` (`rules.py`) and evaluates `EvidenceStrength` (`STRONG >= 0.70`, `MODERATE >= 0.45`, `WEAK > 0.0`, `INSUFFICIENT == 0.0`).
3. `resolve_sensitivity_conflicts()` (`conflict_resolver.py`) preserves all applicable tags, selects `primary_sensitivity` by conservative precedence (`PII_HIGH > FINANCIAL_CONFIDENTIAL > UNKNOWN > NON_SENSITIVE_CANDIDATE`), and sets `review_required=True` for weak/insufficient/conflicting/unknown findings.
4. `CatalogRepository.save_atomic()` (`repository.py`) persists sanitized classifications to `data/metadata/privora_catalog.db` (outside `data/source/`).

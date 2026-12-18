# PRIVORA — Phase 03 Detection Engine (`backend/app/detection/`)

## Architecture & Workflow

1. `DetectionEngine.scan(sample_limit)` (`backend/app/detection/engine.py`) discovers schema via `SchemaDiscoveryEngine`.
2. Retrieves bounded samples per table via `BaseDatabaseAdapter.get_sample_rows()`.
3. Runs all registered `BaseDetector` implementations from `DetectorRegistry`:
   - `MetadataDetector` (`metadata_detector.py`)
   - `RegexValueDetector` (`regex_detector.py`)
   - `FinancialContextDetector` (`context_detector.py`)
   - `FreeTextDetector` (`text_detector.py`)
4. Aggregates evidence via `aggregate_evidence()` (`evidence_scorer.py`) into `ColumnDetectionReport` and `DatabaseDetectionReport` (`backend/app/schemas/detection.py`) with zero raw PII.

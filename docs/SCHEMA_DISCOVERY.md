# PRIVORA — Schema Discovery Engine (`backend/app/core/schema_discovery.py`)

- **`SchemaDiscoveryEngine`** accepts any `BaseDatabaseAdapter` and normalizes engine-specific metadata into Pydantic models (`DatabaseSchema`, `TableSchema`, `ColumnMetadata`, `ForeignKeyMetadata`, `IndexMetadata`, `SampleRowsResult` in `backend/app/schemas/database.py`).
- **Bounded Sampling**: `get_bounded_samples(table_name, limit)` enforces `sample_limit <= 1000` and validates `table_name` against `list_tables()`.
- **AI Readiness**: Normalized `DatabaseSchema` and `SampleRowsResult` structures are ready for Phase 03 deterministic detection and future `backend/app/ai/` semantic classification/NER without exposing raw PII in logs.

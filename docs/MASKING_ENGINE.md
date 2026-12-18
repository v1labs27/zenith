# PRIVORA — Phase 07 Dynamic Masking Engine (`backend/app/masking/`)

- **`DynamicMaskingEngine`** (`engine.py`) verifies exact result-column positions against `ValidatedQueryPlan.lineage`, looks up the `PolicyDecision` by `(source_table, source_column)`, and applies `apply_masking_action()` (`registry.py`).
- **Supported Actions**: `ALLOW`, `REDACT`, `PARTIAL`, `HASH` (`DENY` and unsupported/reserved actions fail securely).

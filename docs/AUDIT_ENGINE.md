# PRIVORA — Phase 08 Persistent Audit Engine (`backend/app/audit/`)

- **Storage**: Append-only SQLite database at `data/metadata/privora_audit.db` (outside `data/source/`), indexed on `request_id`, `timestamp`, `role`, `event_type`, and `execution_status`.
- **Fail-Closed**: `ProtectedQueryExecutionService` persists `ACCESS_ATTEMPT` before SQL validation/execution; if audit persistence fails, execution is aborted (`AUDIT_UNAVAILABLE`).
- **SafeLogger**: Allowlist-based logging (`safe_logger.py`) with control-character stripping (`sanitize_log_field`) and literal-free `compute_query_fingerprint`.
- **Limitation**: A local SQLite file is not tamper-proof against an OS administrator with direct filesystem access.

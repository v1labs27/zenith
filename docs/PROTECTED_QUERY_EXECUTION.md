# PRIVORA — Protected Query Execution (`backend/app/core/execution_service.py`)

Workflow:
`UserContext + SQL` -> `SQLSecurityEngine.validate_query()` -> `ValidatedQueryPlan` -> `adapter.execute_validated_sql(canonical_sql, max_rows)` -> `DynamicMaskingEngine.mask_results()` -> `(ProtectedQueryResponse, SanitizedAuditEvent)`.

Kept internal until Phase 08 persistent audit storage and authentication are integrated.

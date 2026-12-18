# PRIVORA — Phase 06 SQL Security Engine (`backend/app/security/`)

- **SQLGlot (`30.41.0`) AST Pipeline**: `parse_sql()` -> `validate_ast()` -> `resolve_lineage()` -> `analyze_contexts()` -> `PolicyEngine.evaluate()` -> context-restriction check -> `build_canonical_sql()` -> `ValidatedQueryPlan`.
- **Fail-Closed**: Any parse error, disallowed AST node, unknown/ambiguous column, unapproved function, policy denial, or restricted context usage returns `ValidatedQueryPlan(approved=False)` with a sanitized `SQLSecurityErrorCode`.

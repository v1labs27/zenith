# PRIVORA — Phase 05 Policy Engine (`backend/app/policies/`)

- **`PolicyEngine.evaluate()`** (`engine.py`) consumes a trusted `UserContext`, requested `(table, column)` pairs, `SensitivityCatalog`, and `PolicyConfig` (`config/policy_rules.json`).
- **Downstream Contracts**:
  - **SQL Security Engine (Phase 06)**: Will consume `PolicyDecision.access_permitted` and query-context rules (projection alone does not authorize `WHERE`/`JOIN`/`ORDER BY`/`GROUP BY` on sensitive columns).
  - **Dynamic Masking Engine (Phase 07)**: Will consume `PolicyDecision.action` and `masking_params`.
  - **Audit Engine**: Will record sanitized `PolicyEvaluationResult` / `PolicyDecision` models.

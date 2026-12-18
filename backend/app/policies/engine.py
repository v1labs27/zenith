"""PolicyEngine orchestrating RBAC and catalog-driven column authorization."""

from __future__ import annotations

import uuid
from typing import List, Tuple

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.policies.evaluator import evaluate_column
from backend.app.policies.models import PolicyConfig, PolicyDecision, PolicyEvaluationResult
from backend.app.policies.roles import UserContext


class PolicyEngine:
    """Deterministic RBAC and policy evaluation engine."""

    def __init__(self, config: PolicyConfig, catalog: SensitivityCatalog) -> None:
        self.config = config
        self.catalog = catalog

    def evaluate(
        self,
        user: UserContext,
        columns: List[Tuple[str, str]],
        database_id: str,
        request_id: str | None = None,
    ) -> PolicyEvaluationResult:
        req_id = request_id or str(uuid.uuid4())
        decisions: List[PolicyDecision] = []
        for table_name, column_name in columns:
            col = self.catalog.find_column(table_name, column_name)
            decisions.append(
                evaluate_column(
                    request_id=req_id,
                    user=user,
                    col=col,
                    table_name=table_name,
                    column_name=column_name,
                    database_id=database_id,
                    config=self.config,
                    catalog_version=self.catalog.catalog_version,
                )
            )
        return PolicyEvaluationResult(
            request_id=req_id,
            user_id=user.user_id,
            role=user.role.value,
            policy_version=self.config.policy_version,
            catalog_version=self.catalog.catalog_version,
            decisions=decisions,
        )

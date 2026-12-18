"""SQLSecurityEngine orchestrating AST validation, lineage, context, and PolicyEngine."""

from __future__ import annotations

import uuid
from typing import List, Tuple

from backend.app.classification.catalog import SensitivityCatalog
from backend.app.policies.actions import PolicyAction
from backend.app.policies.engine import PolicyEngine
from backend.app.policies.roles import UserContext
from backend.app.schemas.database import DatabaseSchema
from backend.app.security.context_analyzer import analyze_contexts
from backend.app.security.lineage_resolver import resolve_lineage
from backend.app.security.models import (
    QueryLimits,
    SQLSecurityErrorCode,
    ValidatedQueryPlan,
)
from backend.app.security.parser import SQLParseException, parse_sql
from backend.app.security.query_planner import build_canonical_sql
from backend.app.security.statement_validator import validate_ast

_NON_PROJECTION_CONTEXTS = {"WHERE", "JOIN", "GROUP_BY", "ORDER_BY", "HAVING", "AGGREGATE"}


class SQLSecurityEngine:
    """Deterministic SQL Security Engine."""

    def __init__(
        self,
        schema: DatabaseSchema,
        catalog: SensitivityCatalog,
        policy_engine: PolicyEngine,
        limits: QueryLimits | None = None,
    ) -> None:
        self.schema = schema
        self.catalog = catalog
        self.policy_engine = policy_engine
        self.limits = limits or QueryLimits()

    def _reject(
        self,
        req_id: str,
        user: UserContext,
        code: SQLSecurityErrorCode,
        reason: str,
    ) -> ValidatedQueryPlan:
        return ValidatedQueryPlan(
            request_id=req_id,
            user_id=user.user_id,
            role=user.role.value,
            database_id=self.schema.database_id,
            dialect=self.schema.engine,
            approved=False,
            limits=self.limits,
            policy_version=self.policy_engine.config.policy_version,
            catalog_version=self.catalog.catalog_version,
            rejection_code=code,
            rejection_reason=reason,
        )

    def validate_query(
        self,
        sql: str,
        user: UserContext,
        request_id: str | None = None,
    ) -> ValidatedQueryPlan:
        req_id = request_id or str(uuid.uuid4())
        if not user.is_trusted:
            return self._reject(req_id, user, SQLSecurityErrorCode.UNAUTHORIZED_ROLE, "Untrusted UserContext.")

        try:
            ast = parse_sql(sql, dialect=self.schema.engine, limits=self.limits)
            select_ast = validate_ast(ast, limits=self.limits)
            resolved_tables, alias_map, lineage = resolve_lineage(select_ast, self.schema, self.limits)
            usage_contexts = analyze_contexts(select_ast, self.schema, resolved_tables, alias_map)
        except SQLParseException as exc:
            return self._reject(req_id, user, exc.code, exc.message)

        all_cols: List[Tuple[str, str]] = [(u.table_name, u.column_name) for u in usage_contexts]
        eval_res = self.policy_engine.evaluate(
            user=user,
            columns=all_cols,
            database_id=self.schema.database_id,
            request_id=req_id,
        )

        decision_map = {(d.table_name, d.column_name): d for d in eval_res.decisions}

        for d in eval_res.decisions:
            if not d.access_permitted or d.action == PolicyAction.DENY:
                return self._reject(
                    req_id,
                    user,
                    SQLSecurityErrorCode.POLICY_DENIAL,
                    f"Access denied for {d.table_name}.{d.column_name}: {d.reason}",
                )

        # Enforce context restrictions: masked/non-ALLOW columns cannot be used in WHERE/JOIN/GROUP_BY/ORDER_BY/HAVING/AGGREGATE
        for u in usage_contexts:
            d = decision_map[(u.table_name, u.column_name)]
            if d.action != PolicyAction.ALLOW:
                restricted_used = set(u.contexts) & _NON_PROJECTION_CONTEXTS
                if restricted_used:
                    return self._reject(
                        req_id,
                        user,
                        SQLSecurityErrorCode.RESTRICTED_COLUMN_USAGE,
                        f"Masked column {u.table_name}.{u.column_name} ({d.action.value}) cannot be used in {sorted(restricted_used)}.",
                    )

        canonical_sql = build_canonical_sql(select_ast, dialect=self.schema.engine, limits=self.limits)
        return ValidatedQueryPlan(
            request_id=req_id,
            user_id=user.user_id,
            role=user.role.value,
            database_id=self.schema.database_id,
            dialect=self.schema.engine,
            approved=True,
            canonical_sql=canonical_sql,
            resolved_tables=resolved_tables,
            lineage=lineage,
            usage_contexts=usage_contexts,
            decisions=eval_res.decisions,
            limits=self.limits,
            policy_version=self.policy_engine.config.policy_version,
            catalog_version=self.catalog.catalog_version,
        )

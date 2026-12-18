"""Internal ProtectedQueryExecutionService with fail-closed AuditEngine integration."""

from __future__ import annotations

import time
import uuid
from typing import Optional, Tuple

from backend.app.adapters.base import BaseDatabaseAdapter
from backend.app.audit.engine import AuditEngine
from backend.app.audit.events import AuditEventType
from backend.app.audit.models import AuditEventRecord
from backend.app.audit.sanitizer import compute_query_fingerprint
from backend.app.masking.engine import DynamicMaskingEngine
from backend.app.masking.models import ProtectedQueryResponse, SanitizedAuditEvent
from backend.app.policies.roles import UserContext
from backend.app.security.engine import SQLSecurityEngine


class ProtectedQueryExecutionService:
    """Orchestrates validated SQL execution, dynamic masking, and fail-closed audit persistence."""

    def __init__(
        self,
        adapter: BaseDatabaseAdapter,
        security_engine: SQLSecurityEngine,
        masking_engine: Optional[DynamicMaskingEngine] = None,
        audit_engine: Optional[AuditEngine] = None,
    ) -> None:
        self.adapter = adapter
        self.security_engine = security_engine
        self.masking_engine = masking_engine or DynamicMaskingEngine()
        self.audit_engine = audit_engine

    def _record_if_enabled(self, event: AuditEventRecord) -> None:
        if self.audit_engine is not None:
            self.audit_engine.record(event)

    def execute(
        self,
        sql: str,
        user: UserContext,
        request_id: str | None = None,
    ) -> Tuple[ProtectedQueryResponse, SanitizedAuditEvent]:
        start = time.perf_counter()
        req_id = request_id or str(uuid.uuid4())
        db_id = self.security_engine.schema.database_id
        engine_name = self.security_engine.schema.engine
        pol_ver = self.security_engine.policy_engine.config.policy_version
        cat_ver = self.security_engine.catalog.catalog_version

        # 1. Mandatory pre-execution ACCESS_ATTEMPT audit
        try:
            self._record_if_enabled(
                AuditEventRecord(
                    request_id=req_id,
                    event_type=AuditEventType.ACCESS_ATTEMPT,
                    user_id=user.user_id,
                    role=user.role.value,
                    database_id=db_id,
                    database_engine=engine_name,
                    policy_version=pol_ver,
                    catalog_version=cat_ver,
                )
            )
        except Exception:
            elapsed = round(time.perf_counter() - start, 4)
            resp = ProtectedQueryResponse(
                request_id=req_id,
                role=user.role.value,
                database_id=db_id,
                status="ERROR",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                error_code="AUDIT_UNAVAILABLE",
                error_reason="Mandatory audit persistence failed before execution.",
            )
            audit = SanitizedAuditEvent(
                request_id=req_id,
                user_id=user.user_id,
                role=user.role.value,
                database_id=db_id,
                validation_status="ABORTED",
                access_decision="AUDIT_FAILURE",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                failure_reason="AUDIT_UNAVAILABLE",
            )
            return resp, audit

        # 2. SQL Security & Policy validation
        plan = self.security_engine.validate_query(sql, user=user, request_id=req_id)

        if not plan.approved or not plan.canonical_sql:
            elapsed = round(time.perf_counter() - start, 4)
            err_code = plan.rejection_code.value if plan.rejection_code else "DENIED"
            try:
                self._record_if_enabled(
                    AuditEventRecord(
                        request_id=req_id,
                        event_type=AuditEventType.QUERY_DENIED,
                        user_id=user.user_id,
                        role=user.role.value,
                        database_id=db_id,
                        database_engine=engine_name,
                        authorization_decision="DENY",
                        execution_status="DENIED",
                        execution_duration_s=elapsed,
                        policy_version=pol_ver,
                        catalog_version=cat_ver,
                        error_code=err_code,
                    )
                )
            except Exception:
                pass
            resp = ProtectedQueryResponse(
                request_id=req_id,
                role=user.role.value,
                database_id=db_id,
                status="DENIED",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                error_code=err_code,
                error_reason=plan.rejection_reason,
            )
            audit = SanitizedAuditEvent(
                request_id=req_id,
                user_id=user.user_id,
                role=user.role.value,
                database_id=db_id,
                validation_status="REJECTED",
                access_decision="DENY",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                failure_reason=plan.rejection_reason,
            )
            return resp, audit

        qfp = compute_query_fingerprint(plan.canonical_sql)
        ref_cols = [f"{l.source_table}.{l.source_column}" for l in plan.lineage]

        try:
            self._record_if_enabled(
                AuditEventRecord(
                    request_id=req_id,
                    event_type=AuditEventType.QUERY_APPROVED,
                    user_id=user.user_id,
                    role=user.role.value,
                    database_id=db_id,
                    database_engine=engine_name,
                    referenced_tables=plan.resolved_tables,
                    referenced_columns=ref_cols,
                    query_fingerprint=qfp,
                    authorization_decision="ALLOW_MASKED",
                    policy_version=pol_ver,
                    catalog_version=cat_ver,
                )
            )

            self.adapter.connect()
            cols, raw_rows = self.adapter.execute_validated_sql(
                plan.canonical_sql, max_rows=plan.limits.max_rows
            )
            protected_rows, action_counts, total_cells = self.masking_engine.mask_results(
                plan=plan,
                result_columns=cols,
                raw_rows=raw_rows,
            )
            elapsed = round(time.perf_counter() - start, 4)

            self._record_if_enabled(
                AuditEventRecord(
                    request_id=req_id,
                    event_type=AuditEventType.MASKING_APPLIED,
                    user_id=user.user_id,
                    role=user.role.value,
                    database_id=db_id,
                    database_engine=engine_name,
                    referenced_tables=plan.resolved_tables,
                    referenced_columns=ref_cols,
                    query_fingerprint=qfp,
                    masking_action_counts=action_counts,
                    rows_returned=len(protected_rows),
                    policy_version=pol_ver,
                    catalog_version=cat_ver,
                )
            )
            self._record_if_enabled(
                AuditEventRecord(
                    request_id=req_id,
                    event_type=AuditEventType.RESPONSE_READY,
                    user_id=user.user_id,
                    role=user.role.value,
                    database_id=db_id,
                    database_engine=engine_name,
                    referenced_tables=plan.resolved_tables,
                    referenced_columns=ref_cols,
                    query_fingerprint=qfp,
                    authorization_decision="ALLOW_MASKED",
                    execution_status="SUCCEEDED",
                    masking_action_counts=action_counts,
                    rows_returned=len(protected_rows),
                    execution_duration_s=elapsed,
                    policy_version=pol_ver,
                    catalog_version=cat_ver,
                )
            )

            resp = ProtectedQueryResponse(
                request_id=req_id,
                role=user.role.value,
                database_id=db_id,
                status="APPROVED",
                columns=cols,
                rows=protected_rows,
                rows_returned=len(protected_rows),
                total_protected_cells=total_cells,
                masking_action_counts=action_counts,
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
            )
            audit = SanitizedAuditEvent(
                request_id=req_id,
                user_id=user.user_id,
                role=user.role.value,
                database_id=db_id,
                validation_status="APPROVED",
                access_decision="ALLOW_MASKED",
                masking_action_counts=action_counts,
                rows_returned=len(protected_rows),
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
            )
            return resp, audit
        except Exception as exc:
            elapsed = round(time.perf_counter() - start, 4)
            resp = ProtectedQueryResponse(
                request_id=req_id,
                role=user.role.value,
                database_id=db_id,
                status="ERROR",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                error_code="EXECUTION_OR_AUDIT_ERROR",
                error_reason=f"Protected execution failed: {type(exc).__name__}",
            )
            audit = SanitizedAuditEvent(
                request_id=req_id,
                user_id=user.user_id,
                role=user.role.value,
                database_id=db_id,
                validation_status="APPROVED",
                access_decision="ERROR",
                policy_version=pol_ver,
                catalog_version=cat_ver,
                elapsed_seconds=elapsed,
                failure_reason=type(exc).__name__,
            )
            return resp, audit

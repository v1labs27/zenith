"""AuditEngine coordinating persistent audit repository and SafeLogger."""

from __future__ import annotations

from typing import List, Optional

from backend.app.audit.analytics import compute_audit_analytics
from backend.app.audit.events import AuditEventType
from backend.app.audit.models import AuditAnalyticsSummary, AuditEventRecord
from backend.app.audit.repository import AuditRepository
from backend.app.audit.safe_logger import SafeLogger


class AuditEngine:
    """Fail-closed audit engine for recording and retrieving sanitized events."""

    def __init__(
        self,
        repository: AuditRepository | None = None,
        logger: SafeLogger | None = None,
    ) -> None:
        self.repository = repository or AuditRepository()
        self.logger = logger or SafeLogger()

    def record(self, event: AuditEventRecord) -> None:
        """Persist event; raises on storage failure (fail-closed)."""
        try:
            self.repository.append(event)
            self.logger.log_event(event)
        except Exception as exc:
            self.logger.log_operational_alert("AUDIT_PERSISTENCE_FAILED", type(exc).__name__)
            raise

    def get_request_events(self, request_id: str) -> List[AuditEventRecord]:
        return self.repository.query_events(request_id=request_id, limit=100)

    def get_analytics(self, limit: int = 1000) -> AuditAnalyticsSummary:
        events = self.repository.query_events(limit=limit)
        return compute_audit_analytics(events)

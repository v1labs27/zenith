"""Allowlist-based SafeLogger preventing raw PII, secrets, and log injection."""

from __future__ import annotations

import logging

from backend.app.audit.models import AuditEventRecord
from backend.app.audit.sanitizer import sanitize_log_field


class SafeLogger:
    """Logs only approved, sanitized metadata fields."""

    def __init__(self, name: str = "privora.audit") -> None:
        self._logger = logging.getLogger(name)
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)

    def log_event(self, event: AuditEventRecord) -> str:
        msg = (
            f"event_type={event.event_type.value} "
            f"request_id={sanitize_log_field(event.request_id, 64)} "
            f"role={sanitize_log_field(event.role, 32)} "
            f"decision={sanitize_log_field(event.authorization_decision, 32)} "
            f"status={sanitize_log_field(event.execution_status, 32)} "
            f"error={sanitize_log_field(event.error_code, 64)}"
        )
        self._logger.info(msg)
        return msg

    def log_operational_alert(self, code: str, detail: str) -> str:
        msg = f"ALERT code={sanitize_log_field(code, 64)} detail={sanitize_log_field(detail, 128)}"
        self._logger.error(msg)
        return msg

"""Append-only SQLite AuditRepository (outside data/source/)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import List, Optional

from backend.app.audit.events import AuditEventType
from backend.app.audit.models import AuditEventRecord

DEFAULT_AUDIT_DB = Path("data/metadata/privora_audit.db")


class AuditRepository:
    """Transactional, append-only SQLite repository for audit events."""

    def __init__(self, db_path: Path = DEFAULT_AUDIT_DB) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, timeout=10.0)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_events (
                    seq_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT UNIQUE NOT NULL,
                    request_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    user_id TEXT,
                    role TEXT,
                    database_id TEXT NOT NULL,
                    execution_status TEXT,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_req ON audit_events(request_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_ts ON audit_events(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_role ON audit_events(role)")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_type ON audit_events(event_type)")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_audit_status ON audit_events(execution_status)")
            conn.commit()

    def append(self, event: AuditEventRecord) -> None:
        """Append a single audit event transactionally (no update/delete)."""
        conn = self._connect()
        try:
            conn.execute("BEGIN")
            conn.execute(
                """
                INSERT INTO audit_events (
                    event_id, request_id, event_type, timestamp,
                    user_id, role, database_id, execution_status, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.request_id,
                    event.event_type.value,
                    event.timestamp.isoformat(),
                    event.user_id,
                    event.role,
                    event.database_id,
                    event.execution_status,
                    event.model_dump_json(),
                ),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def query_events(
        self,
        request_id: Optional[str] = None,
        role: Optional[str] = None,
        event_type: Optional[AuditEventType] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[AuditEventRecord]:
        clauses = []
        params: list = []
        if request_id:
            clauses.append("request_id = ?")
            params.append(request_id)
        if role:
            clauses.append("role = ?")
            params.append(role)
        if event_type:
            clauses.append("event_type = ?")
            params.append(event_type.value)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT payload_json FROM audit_events {where_sql} ORDER BY seq_id ASC LIMIT ? OFFSET ?"
        params.extend([min(limit, 1000), max(0, offset)])

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [AuditEventRecord.model_validate(json.loads(r[0])) for r in rows]

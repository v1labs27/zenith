"""Server-side trusted role resolution (never trusts client-supplied roles)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from backend.app.policies.roles import Role, UserContext


class RoleAssignment(BaseModel):
    """Server-side mapping from Clerk subject to PRIVORA role and DB scope."""

    subject: str
    role: Role
    authorized_databases: List[str] = Field(default_factory=list)
    active: bool = True


class RoleAssignmentStore:
    """Trusted server-side authorization store."""

    def __init__(self, assignments: Dict[str, RoleAssignment] | None = None) -> None:
        self._assignments: Dict[str, RoleAssignment] = dict(assignments or {})

    @classmethod
    def from_json_file(cls, path: Path) -> "RoleAssignmentStore":
        if not path.is_file():
            return cls()
        raw = json.loads(path.read_text(encoding="utf-8"))
        assignments = {
            item["subject"]: RoleAssignment.model_validate(item)
            for item in raw.get("assignments", [])
        }
        return cls(assignments)

    def resolve_user_context(self, subject: str, session_id: str) -> Optional[UserContext]:
        assignment = self._assignments.get(subject)
        if assignment is None or not assignment.active:
            return None
        return UserContext(
            user_id=subject,
            role=assignment.role,
            auth_context_ref=f"clerk:{session_id}",
            authorized_databases=list(assignment.authorized_databases),
            is_trusted=True,
        )

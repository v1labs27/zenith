"""Canonical RBAC role model and trusted UserContext."""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Role(str, Enum):
    """Canonical PRIVORA roles."""

    ADMIN = "Admin"
    SUPPORT = "Support"
    ANALYST = "Analyst"
    AUDITOR = "Auditor"


class UserContext(BaseModel):
    """Trusted internal user context (never constructed from untrusted frontend claims)."""

    user_id: str = Field(min_length=1)
    role: Role
    auth_context_ref: str = Field(min_length=1)
    authorized_purpose: Optional[str] = None
    authorized_databases: List[str] = Field(default_factory=list)
    is_trusted: bool = True

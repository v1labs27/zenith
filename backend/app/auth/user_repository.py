"""Persistent SQLite user and role-invitation repository (outside data/source/)."""

from __future__ import annotations

import hashlib
import json
import secrets
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from pydantic import BaseModel, Field

from backend.app.auth.role_resolver import RoleAssignmentStore
from backend.app.policies.roles import Role, UserContext

DEFAULT_USERS_DB = Path("data/metadata/privora_users.db")


class UserRecord(BaseModel):
    user_id: str
    clerk_subject: str
    requested_role: Role
    authorized_role: Optional[Role] = None
    authorized_databases: List[str] = Field(default_factory=list)
    status: str  # PENDING | ACTIVE | REVOKED
    created_at: str
    updated_at: str
    authorized_by: Optional[str] = None


class InvitationRecord(BaseModel):
    invitation_id: str
    role: Role
    authorized_databases: List[str]
    intended_email: Optional[str] = None
    expires_at: str
    max_uses: int
    uses_count: int
    created_by: str
    created_at: str


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


class UserRepository:
    """Persistent, fail-closed user & invitation store."""

    def __init__(self, db_path: Path = DEFAULT_USERS_DB) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, timeout=10.0)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    clerk_subject TEXT UNIQUE NOT NULL,
                    requested_role TEXT NOT NULL,
                    authorized_role TEXT,
                    authorized_databases TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    authorized_by TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS invitations (
                    invitation_id TEXT PRIMARY KEY,
                    token_hash TEXT UNIQUE NOT NULL,
                    role TEXT NOT NULL,
                    authorized_databases TEXT NOT NULL,
                    intended_email TEXT,
                    expires_at TEXT NOT NULL,
                    max_uses INTEGER NOT NULL,
                    uses_count INTEGER NOT NULL DEFAULT 0,
                    created_by TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _row_to_user(self, row: tuple) -> UserRecord:
        return UserRecord(
            user_id=row[0],
            clerk_subject=row[1],
            requested_role=Role(row[2]),
            authorized_role=Role(row[3]) if row[3] else None,
            authorized_databases=json.loads(row[4]),
            status=row[5],
            created_at=row[6],
            updated_at=row[7],
            authorized_by=row[8],
        )

    def get_by_subject(self, clerk_subject: str) -> Optional[UserRecord]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT user_id, clerk_subject, requested_role, authorized_role, authorized_databases, status, created_at, updated_at, authorized_by FROM users WHERE clerk_subject = ?",
                (clerk_subject,),
            ).fetchone()
        return self._row_to_user(row) if row else None

    def resolve_user_context(self, subject: str, session_id: str) -> Optional[UserContext]:
        rec = self.get_by_subject(subject)
        if rec is None or rec.status != "ACTIVE" or rec.authorized_role is None:
            return None
        return UserContext(
            user_id=rec.clerk_subject,
            role=rec.authorized_role,
            auth_context_ref=f"clerk:{session_id}",
            authorized_databases=list(rec.authorized_databases),
            is_trusted=True,
        )

    def migrate_from_role_store(self, store: RoleAssignmentStore) -> int:
        now = datetime.now(timezone.utc).isoformat()
        migrated = 0
        with self._connect() as conn:
            for sub, assign in store._assignments.items():
                existing = conn.execute("SELECT 1 FROM users WHERE clerk_subject = ?", (sub,)).fetchone()
                if existing:
                    continue
                status = "ACTIVE" if assign.active else "REVOKED"
                conn.execute(
                    """
                    INSERT INTO users (user_id, clerk_subject, requested_role, authorized_role, authorized_databases, status, created_at, updated_at, authorized_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(uuid.uuid4()),
                        sub,
                        assign.role.value,
                        assign.role.value if assign.active else None,
                        json.dumps(assign.authorized_databases),
                        status,
                        now,
                        now,
                        "migration:role_assignments.json",
                    ),
                )
                migrated += 1
            conn.commit()
        return migrated

    def create_invitation(
        self,
        role: Role,
        authorized_databases: List[str],
        created_by: str,
        expires_hours: int = 24,
        max_uses: int = 1,
        intended_email: Optional[str] = None,
    ) -> Tuple[str, InvitationRecord]:
        raw_token = f"priv_inv_{secrets.token_urlsafe(24)}"
        now = datetime.now(timezone.utc)
        expires = now + timedelta(hours=expires_hours)
        inv_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO invitations (invitation_id, token_hash, role, authorized_databases, intended_email, expires_at, max_uses, uses_count, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
                """,
                (
                    inv_id,
                    _hash_token(raw_token),
                    role.value,
                    json.dumps(authorized_databases),
                    intended_email,
                    expires.isoformat(),
                    max_uses,
                    created_by,
                    now.isoformat(),
                ),
            )
            conn.commit()
        return raw_token, InvitationRecord(
            invitation_id=inv_id,
            role=role,
            authorized_databases=authorized_databases,
            intended_email=intended_email,
            expires_at=expires.isoformat(),
            max_uses=max_uses,
            uses_count=0,
            created_by=created_by,
            created_at=now.isoformat(),
        )

    def onboard_user(
        self,
        clerk_subject: str,
        requested_role: Role,
        invitation_token: Optional[str] = None,
    ) -> UserRecord:
        """Idempotently onboard a verified Clerk user; never overwrites an existing ACTIVE role."""
        existing = self.get_by_subject(clerk_subject)
        if existing is not None:
            return existing

        now = datetime.now(timezone.utc)
        auth_role: Optional[Role] = None
        auth_dbs: List[str] = []
        status = "PENDING"
        auth_by: Optional[str] = None

        conn = self._connect()
        try:
            conn.execute("BEGIN")
            if invitation_token:
                th = _hash_token(invitation_token.strip())
                inv = conn.execute(
                    "SELECT invitation_id, role, authorized_databases, expires_at, max_uses, uses_count FROM invitations WHERE token_hash = ?",
                    (th,),
                ).fetchone()
                if inv is None:
                    raise ValueError("INVALID_INVITATION")
                if datetime.fromisoformat(inv[3]) < now:
                    raise ValueError("EXPIRED_INVITATION")
                if inv[5] >= inv[4]:
                    raise ValueError("INVITATION_EXHAUSTED")
                conn.execute("UPDATE invitations SET uses_count = uses_count + 1 WHERE invitation_id = ?", (inv[0],))
                auth_role = Role(inv[1])
                auth_dbs = json.loads(inv[2])
                status = "ACTIVE"
                auth_by = f"invitation:{inv[0]}"

            uid = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO users (user_id, clerk_subject, requested_role, authorized_role, authorized_databases, status, created_at, updated_at, authorized_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    uid,
                    clerk_subject,
                    requested_role.value,
                    auth_role.value if auth_role else None,
                    json.dumps(auth_dbs),
                    status,
                    now.isoformat(),
                    now.isoformat(),
                    auth_by,
                ),
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
        rec = self.get_by_subject(clerk_subject)
        assert rec is not None
        return rec

    def list_users(self, limit: int = 100) -> List[UserRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT user_id, clerk_subject, requested_role, authorized_role, authorized_databases, status, created_at, updated_at, authorized_by FROM users ORDER BY created_at DESC LIMIT ?",
                (min(limit, 500),),
            ).fetchall()
        return [self._row_to_user(r) for r in rows]

    def approve_user(
        self,
        clerk_subject: str,
        role: Role,
        authorized_databases: List[str],
        approved_by: str,
    ) -> Optional[UserRecord]:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE users SET authorized_role = ?, authorized_databases = ?, status = 'ACTIVE', updated_at = ?, authorized_by = ?
                WHERE clerk_subject = ?
                """,
                (role.value, json.dumps(authorized_databases), now, approved_by, clerk_subject),
            )
            conn.commit()
        return self.get_by_subject(clerk_subject)

    def revoke_user(self, clerk_subject: str, revoked_by: str) -> Optional[UserRecord]:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET status = 'REVOKED', updated_at = ?, authorized_by = ? WHERE clerk_subject = ?",
                (now, revoked_by, clerk_subject),
            )
            conn.commit()
        return self.get_by_subject(clerk_subject)

"""Phase 11-B dynamic user onboarding, invitation, and RBAC persistence tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.auth.role_resolver import RoleAssignment, RoleAssignmentStore
from backend.app.auth.user_repository import UserRepository
from backend.app.policies.roles import Role


def test_migration_onboarding_invitations_and_revocation(tmp_path: Path):
    repo = UserRepository(db_path=tmp_path / "users.db")
    store = RoleAssignmentStore(
        {"user_sup_1": RoleAssignment(subject="user_sup_1", role=Role.SUPPORT, authorized_databases=["sqlite_saffron"])}
    )
    assert repo.migrate_from_role_store(store) == 1
    assert repo.migrate_from_role_store(store) == 0  # idempotent

    # Pending user without invitation has no banking privileges
    pending = repo.onboard_user("user_new_1", requested_role=Role.ADMIN)
    assert pending.status == "PENDING"
    assert pending.authorized_role is None
    assert repo.resolve_user_context("user_new_1", "sess1") is None

    # Repeated onboarding does not overwrite
    again = repo.onboard_user("user_new_1", requested_role=Role.SUPPORT)
    assert again.user_id == pending.user_id

    # Admin approves
    approved = repo.approve_user("user_new_1", Role.ANALYST, ["sqlite_saffron"], approved_by="admin_1")
    assert approved is not None
    assert approved.status == "ACTIVE"
    ctx = repo.resolve_user_context("user_new_1", "sess2")
    assert ctx is not None and ctx.role == Role.ANALYST

    # Admin revokes
    revoked = repo.revoke_user("user_new_1", revoked_by="admin_1")
    assert revoked is not None and revoked.status == "REVOKED"
    assert repo.resolve_user_context("user_new_1", "sess3") is None

    # Invitation redemption
    raw_tok, _ = repo.create_invitation(Role.AUDITOR, ["sqlite_saffron"], created_by="admin_1", max_uses=1)
    invited = repo.onboard_user("user_inv_1", requested_role=Role.ADMIN, invitation_token=raw_tok)
    assert invited.status == "ACTIVE"
    assert invited.authorized_role == Role.AUDITOR  # bound to invitation, not requested_role

    # Exhausted invitation rejected
    with pytest.raises(ValueError, match="INVITATION_EXHAUSTED"):
        repo.onboard_user("user_inv_2", requested_role=Role.SUPPORT, invitation_token=raw_tok)

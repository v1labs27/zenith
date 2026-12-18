#!/usr/bin/env python3
"""One-time operator-only administrator bootstrap script."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.auth.user_repository import UserRepository
from backend.app.policies.roles import Role


def main() -> int:
    ap = argparse.ArgumentParser(description="One-time PRIVORA Admin bootstrap.")
    ap.add_argument("--subject", required=True, help="Verified Clerk user subject (user_...)")
    ap.add_argument("--confirm", action="store_true", help="Explicitly confirm Admin assignment")
    args = ap.parse_args()

    if not args.confirm:
        print("Refusing to bootstrap without --confirm.")
        return 1

    repo = UserRepository()
    existing_admins = [u for u in repo.list_users() if u.status == "ACTIVE" and u.authorized_role == Role.ADMIN]
    if existing_admins:
        print(f"Bootstrap disabled: active Admin already exists ({existing_admins[0].clerk_subject}).")
        return 1

    rec = repo.approve_user(
        clerk_subject=args.subject,
        role=Role.ADMIN,
        authorized_databases=["sqlite_saffron", "postgres_privora"],
        approved_by="operator:bootstrap_admin",
    )
    if rec is None:
        print(f"User {args.subject!r} not found in privora_users.db.")
        return 1
    print(f"Bootstrapped Admin: {rec.clerk_subject} (status={rec.status})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

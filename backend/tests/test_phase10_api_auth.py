"""Phase 10 Clerk JWT verification and FastAPI v1 integration tests."""

from __future__ import annotations

import time
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from backend.app.api.main import create_app
from backend.app.auth.models import ClerkConfig
from backend.app.auth.role_resolver import RoleAssignment, RoleAssignmentStore
from backend.app.policies.roles import Role


def _generate_rsa_pair():
    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return priv, priv.public_key()


class _StubJWKSClient:
    def __init__(self, pub_key: Any, kid: str = "kid1") -> None:
        self.pub_key = pub_key
        self.kid = kid

    def get_signing_key(self, kid: str) -> Any:
        if kid != self.kid:
            from backend.app.auth.token_verifier import TokenVerificationError
            raise TokenVerificationError("UNKNOWN_SIGNING_KEY", "Unknown kid")
        return self.pub_key


def _make_token(priv_key: Any, **overrides: Any) -> str:
    now = int(time.time())
    payload = {
        "sub": "user_sup_1",
        "sid": "sess_1",
        "iss": "https://test.clerk.accounts.dev",
        "iat": now - 10,
        "exp": now + 300,
        "azp": "http://localhost:3000",
    }
    payload.update(overrides)
    return jwt.encode(payload, priv_key, algorithm="RS256", headers={"kid": "kid1"})


def test_auth_and_api_v1_endpoints(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("PRIVORA_HMAC_KEY", "unit-test-strong-hmac-key-32bytes!!")
    priv, pub = _generate_rsa_pair()
    app = create_app()
    app.state.clerk_config = ClerkConfig(
        issuer="https://test.clerk.accounts.dev",
        jwks_url="https://test.clerk.accounts.dev/.well-known/jwks.json",
        authorized_parties=["http://localhost:3000"],
    )
    app.state.jwks_client = _StubJWKSClient(pub)
    app.state.role_store = RoleAssignmentStore(
        {
            "user_sup_1": RoleAssignment(
                subject="user_sup_1",
                role=Role.SUPPORT,
                authorized_databases=["sqlite_saffron"],
            )
        }
    )

    client = TestClient(app)

    # Public health
    assert client.get("/api/v1/health").status_code == 200

    # Missing token -> 401
    assert client.get("/api/v1/auth/me").status_code == 401

    # Expired token -> 401
    exp_tok = _make_token(priv, exp=int(time.time()) - 10)
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {exp_tok}"}).status_code == 401

    # Wrong issuer -> 401
    bad_iss = _make_token(priv, iss="https://evil.example.com")
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad_iss}"}).status_code == 401

    # Unassigned Clerk user -> 403
    unassigned = _make_token(priv, sub="user_unknown")
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {unassigned}"}).status_code == 403

    # Valid Support user
    tok = _make_token(priv)
    headers = {"Authorization": f"Bearer {tok}"}
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "Support"

    # Protected query execution on SQLite
    exec_res = client.post(
        "/api/v1/query/execute",
        headers=headers,
        json={"database_id": "sqlite_saffron", "sql": "SELECT pan_no FROM kyc_records LIMIT 1"},
    )
    assert exec_res.status_code == 200
    body = exec_res.json()
    assert body["status"] == "APPROVED"
    assert body["rows"][0]["pan_no"].startswith("XXXXX")

    # Analytics forbidden for Support -> 403
    assert client.get("/api/v1/analytics", headers=headers).status_code == 403

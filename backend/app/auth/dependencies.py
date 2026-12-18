"""FastAPI authentication & authorization dependencies."""

from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.app.auth.models import AuthenticatedIdentity
from backend.app.auth.token_verifier import TokenVerificationError, verify_clerk_jwt
from backend.app.policies.roles import UserContext

_BEARER = HTTPBearer(auto_error=False)


def get_verified_identity(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(_BEARER),
) -> AuthenticatedIdentity:
    """Verify Clerk Bearer token without requiring an existing PRIVORA role."""
    if creds is None or not creds.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "MISSING_TOKEN", "message": "Authorization Bearer token required."},
        )

    clerk_cfg = getattr(request.app.state, "clerk_config", None)
    jwks_client = getattr(request.app.state, "jwks_client", None)
    if clerk_cfg is None or jwks_client is None or not clerk_cfg.issuer:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error_code": "AUTH_NOT_CONFIGURED", "message": "Clerk authentication is not configured."},
        )

    try:
        return verify_clerk_jwt(creds.credentials, clerk_cfg, jwks_client)
    except TokenVerificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": exc.code, "message": exc.message},
        ) from exc


def get_current_user_context(
    request: Request,
    identity: AuthenticatedIdentity = Depends(get_verified_identity),
) -> UserContext:
    """Resolve server-side UserContext from verified Clerk identity."""
    role_store = getattr(request.app.state, "role_store", None)
    user_ctx = role_store.resolve_user_context(identity.subject, identity.session_id) if role_store else None
    if user_ctx is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error_code": "UNAUTHORIZED_USER", "message": "User has no active PRIVORA role assignment."},
        )
    return user_ctx

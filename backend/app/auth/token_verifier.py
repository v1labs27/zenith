"""Standards-compliant Clerk RS256 JWT verification via trusted JWKS."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

import httpx
import jwt
from jwt import PyJWK

from backend.app.auth.models import AuthenticatedIdentity, ClerkConfig


class TokenVerificationError(Exception):
    """Sanitized authentication failure (never exposes tokens or keys)."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ClerkJWKSClient:
    """Bounded-cache JWKS fetcher for a single trusted Clerk JWKS URL."""

    def __init__(self, jwks_url: str, ttl_seconds: int = 300, timeout_s: float = 5.0) -> None:
        self.jwks_url = jwks_url
        self.ttl_seconds = ttl_seconds
        self.timeout_s = timeout_s
        self._keys: Dict[str, Any] = {}
        self._fetched_at: float = 0.0

    def _refresh(self) -> None:
        resp = httpx.get(self.jwks_url, timeout=self.timeout_s)
        resp.raise_for_status()
        data = resp.json()
        self._keys = {k["kid"]: PyJWK.from_dict(k).key for k in data.get("keys", []) if "kid" in k}
        self._fetched_at = time.monotonic()

    def get_signing_key(self, kid: str) -> Any:
        now = time.monotonic()
        if not self._keys or (now - self._fetched_at) > self.ttl_seconds or kid not in self._keys:
            self._refresh()
        key = self._keys.get(kid)
        if key is None:
            raise TokenVerificationError("UNKNOWN_SIGNING_KEY", "Signing key not found in JWKS.")
        return key


def verify_clerk_jwt(
    token: str,
    config: ClerkConfig,
    jwks_client: ClerkJWKSClient,
) -> AuthenticatedIdentity:
    """Verify Clerk session JWT signature, algorithm, issuer, expiry, and claims."""
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise TokenVerificationError("INVALID_TOKEN", "Malformed JWT header.") from exc

    alg = header.get("alg")
    if alg != "RS256":
        raise TokenVerificationError("UNSUPPORTED_ALGORITHM", "Only RS256 tokens are accepted.")

    kid = header.get("kid")
    if not kid:
        raise TokenVerificationError("MISSING_KID", "Token header missing key ID.")

    signing_key = jwks_client.get_signing_key(kid)

    options = {"require": ["exp", "iat", "iss", "sub"]}
    decode_kwargs: Dict[str, Any] = {
        "algorithms": ["RS256"],
        "issuer": config.issuer,
        "options": options,
    }
    if config.audience:
        decode_kwargs["audience"] = config.audience
    else:
        options["verify_aud"] = False

    try:
        claims = jwt.decode(token, signing_key, **decode_kwargs)
    except jwt.ExpiredSignatureError as exc:
        raise TokenVerificationError("TOKEN_EXPIRED", "Session token has expired.") from exc
    except jwt.InvalidIssuerError as exc:
        raise TokenVerificationError("INVALID_ISSUER", "Token issuer mismatch.") from exc
    except jwt.InvalidAudienceError as exc:
        raise TokenVerificationError("INVALID_AUDIENCE", "Token audience mismatch.") from exc
    except jwt.PyJWTError as exc:
        raise TokenVerificationError("INVALID_TOKEN", "Token verification failed.") from exc

    azp: Optional[str] = claims.get("azp")
    if azp is not None and config.authorized_parties and azp not in config.authorized_parties:
        raise TokenVerificationError("UNAUTHORIZED_PARTY", "Token authorized party is not permitted.")

    sub = str(claims.get("sub", "")).strip()
    sid = str(claims.get("sid", "")).strip() or "unknown_session"
    if not sub:
        raise TokenVerificationError("INVALID_SUBJECT", "Token missing subject.")

    return AuthenticatedIdentity(
        subject=sub,
        session_id=sid,
        issuer=str(claims["iss"]),
        authorized_party=azp,
    )

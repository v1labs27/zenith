"""Authentication models and Clerk configuration."""

from __future__ import annotations

import os
from typing import List, Optional

from pydantic import BaseModel, Field


class ClerkConfig(BaseModel):
    """Server-side Clerk configuration loaded from environment variables."""

    issuer: str = Field(default="")
    jwks_url: str = Field(default="")
    authorized_parties: List[str] = Field(default_factory=list)
    audience: Optional[str] = None
    jwks_cache_ttl_seconds: int = Field(default=300, ge=30, le=3600)

    @classmethod
    def from_env(cls) -> "ClerkConfig":
        issuer = os.getenv("CLERK_ISSUER", "").strip()
        jwks_url = os.getenv("CLERK_JWKS_URL", "").strip() or (
            f"{issuer.rstrip('/')}/.well-known/jwks.json" if issuer else ""
        )
        azp_raw = os.getenv("CLERK_AUTHORIZED_PARTIES", "").strip()
        azp = [p.strip() for p in azp_raw.split(",") if p.strip()]
        aud = os.getenv("CLERK_AUDIENCE", "").strip() or None
        return cls(
            issuer=issuer,
            jwks_url=jwks_url,
            authorized_parties=azp,
            audience=aud,
        )


class AuthenticatedIdentity(BaseModel):
    """Verified Clerk identity prior to PRIVORA role resolution."""

    subject: str
    session_id: str
    issuer: str
    authorized_party: Optional[str] = None

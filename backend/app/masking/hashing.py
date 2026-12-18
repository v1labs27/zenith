"""Deterministic keyed HMAC-SHA256 hashing."""

from __future__ import annotations

import hashlib
import hmac
import os
from typing import Any

_INSECURE_PLACEHOLDERS = {
    "",
    "changeme",
    "replace_with_secure_key",
    "secret",
    "test",
    "default",
}


def load_hmac_key(env_var: str = "PRIVORA_HMAC_KEY") -> bytes:
    """Load and validate a cryptographically strong HMAC secret key from env."""
    raw = os.getenv(env_var, "").strip()
    if not raw or raw.lower() in _INSECURE_PLACEHOLDERS or len(raw) < 16:
        raise ValueError(
            f"Missing or insecure HMAC key in environment variable {env_var!r} (min 16 chars required)."
        )
    return raw.encode("utf-8")


def hmac_sha256_value(
    value: Any,
    key: bytes,
    domain: str,
    key_version: str = "v1",
) -> Any:
    """Compute domain-separated HMAC-SHA256 digest."""
    if value is None:
        return None
    canonical = f"{key_version}|{domain}|{str(value).strip()}".encode("utf-8")
    digest = hmac.new(key, canonical, hashlib.sha256).hexdigest()
    return f"HMAC_{key_version}_{digest[:16].upper()}"

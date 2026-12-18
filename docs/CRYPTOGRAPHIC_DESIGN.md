# PRIVORA — Cryptographic Design (`backend/app/masking/hashing.py`)

- **Algorithm**: HMAC-SHA256 (`hmac.new(key, canonical, hashlib.sha256)`).
- **Key Management**: Loaded from `PRIVORA_HMAC_KEY` (minimum 16 characters; insecure placeholders rejected). Never hardcoded or logged.
- **Domain Separation**: `f"{key_version}|{domain}|{value}"` where `domain = f"{database_id}.{table}.{column}"`, preventing cross-column/cross-database correlation.
- **Limitations**: HMAC provides deterministic pseudonymization, not encryption or protection against frequency analysis on low-entropy domains.

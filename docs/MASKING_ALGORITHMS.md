# PRIVORA — Masking Algorithms

- **Redaction (`redaction.py`)**: Replaces any non-null value with `[REDACTED]` without revealing length or format.
- **Partial Masking (`partial.py`)**: Information-type-specific masking for `AADHAAR_NUMBER` (`XXXX-XXXX-1234`), `CARD_NUMBER` (`XXXX-XXXX-XXXX-1234`), `PHONE_NUMBER`, `ACCOUNT_NUMBER`, `PAN_NUMBER` (`XXXXX1234F`), `EMAIL_ADDRESS` (`a***@domain`), and `PERSONAL_NAME` (`A*** B***`), with restrictive `[REDACTED]` fallback for short/malformed values.
- **HMAC-SHA256 (`hashing.py`)**: Domain-separated keyed hashing (`HMAC_v1_<16-hex>`).

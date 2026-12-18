# PRIVORA — Classification Rules & Thresholds (`rule_version = 1.0.0`)

- **PII_HIGH**: `PERSONAL_NAME`, `PHONE_NUMBER`, `EMAIL_ADDRESS`, `AADHAAR_NUMBER`, `PAN_NUMBER`, `SSN`, `PASSPORT_NUMBER`, `DATE_OF_BIRTH`, `POSTAL_ADDRESS`, `CUSTOMER_IDENTIFIER`, `KYC_INFORMATION`, `EMBEDDED_PII`, `CARD_NUMBER`.
- **FINANCIAL_CONFIDENTIAL**: `ACCOUNT_NUMBER`, `CARD_NUMBER` (overlapping), `ACCOUNT_BALANCE`, `TRANSACTION_AMOUNT`, `INCOME`, `LOAN_AMOUNT`, `CREDIT_LIMIT`.
- **UNKNOWN**: `UNKNOWN` (never treated as safe for unrestricted access).
- **Evidence Thresholds**: `STRONG >= 0.70`, `MODERATE >= 0.45`, `WEAK > 0.0`, `INSUFFICIENT == 0.0` (or `non_null_count == 0`).

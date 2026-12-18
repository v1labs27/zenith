# PRIVORA — Sensitive Column Candidates

Preliminary classification using `PII_HIGH`, `FINANCIAL_CONFIDENTIAL`, `NON_SENSITIVE_CANDIDATE`, and `UNKNOWN`.

| Table | Column | Type | Candidate Tag | Detected Info Type | Suggested Masking |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `customers` | `cust_nm`, `pita_nm` | VARCHAR(80) | `PII_HIGH` | Personal / parent name | Tokenize / Redact |
| `customers` | `dob_dt` | DATE | `PII_HIGH` | Date of birth | Year-only / Redact |
| `customers` | `mob_no`, `alt_mob` | VARCHAR(20) | `PII_HIGH` | Indian phone number | Partial (`XXXXXX1234`) / Redact |
| `customers` | `emailid` | VARCHAR(80) | `PII_HIGH` | Email address | Partial (`a***@domain`) / Redact |
| `customers` | `addr_line1`, `addr_line2` | VARCHAR(120) | `PII_HIGH` | Street address | Redact |
| `international_customers` | `ssn` | VARCHAR(11) | `PII_HIGH` | US SSN | Redact |
| `international_customers` | `us_addr`, `us_phone` | VARCHAR | `PII_HIGH` | US address / phone | Redact / Partial |
| `kyc_records` | `pan_no` | VARCHAR(10) | `PII_HIGH` | Indian PAN | Partial (`XXXXX1234A`) / Redact |
| `kyc_records` | `aadhaar_no` | VARCHAR(16) | `PII_HIGH` | Indian Aadhaar | Partial (`XXXX-XXXX-1234`) / Redact |
| `kyc_records` | `kyc_meta` | TEXT | `PII_HIGH` | Free-text KYC metadata | Entity scrub / Redact |
| `accounts` | `account_no` | VARCHAR(16) | `FINANCIAL_CONFIDENTIAL` | Bank account number | Partial / Hash |
| `accounts` | `curr_bal`, `od_limit_inr` | DECIMAL(15,2) | `FINANCIAL_CONFIDENTIAL` | Account balance / OD limit | Bucket / Role-gated |
| `accounts` | `nominee_nm` | VARCHAR(80) | `PII_HIGH` | Nominee name | Redact / Tokenize |
| `accounts` | `extra_info` | TEXT | `UNKNOWN` | Sparse free-text (95.9% NULL) | Entity scrub |
| `cards` | `CARD_NO` | VARCHAR(19) | `PII_HIGH` | Payment card number | Partial (`4111-XXXX-XXXX-1111`) / Hash |
| `cards` | `NAME_ON_CARD` | VARCHAR(26) | `PII_HIGH` | Cardholder name | Tokenize |
| `cards` | `CREDIT_LIMIT`, `OUTSTANDING_AMT` | DECIMAL(15,2) | `FINANCIAL_CONFIDENTIAL` | Card credit / balance | Bucket |
| `loan_applications` | `declared_income_inr`, `sanctioned_amt_inr`, `credit_score` | DECIMAL/INT | `FINANCIAL_CONFIDENTIAL` | Income / loan / credit score | Bucket / Role-gated |
| `loan_applications` | `col_7` | VARCHAR(12) | `UNKNOWN` | Ambiguous column (90.9% NULL) | Inspect / Redact |
| `loan_applications` | `remarks` | TEXT | `PII_HIGH` | Free-text remarks | Entity scrub |
| `support_tickets` | `ticket_text`, `notes` | TEXT | `PII_HIGH` | Free-text with embedded PII | Entity scrub / Tokenize |
| `transactions` | `amount_inr`, `bal_after`, `ref_no`, `rrn` | DECIMAL/VARCHAR | `FINANCIAL_CONFIDENTIAL` | Transaction amounts & refs | Bucket / Hash |
| `transactions` | `counterparty`, `narration` | VARCHAR/TEXT | `FINANCIAL_CONFIDENTIAL` | Counterparty & narration | Entity scrub |
| `branches` | `branch_code`, `ifsc`, `city`, `state`, `region` | VARCHAR | `NON_SENSITIVE_CANDIDATE` | Public branch metadata | Raw |

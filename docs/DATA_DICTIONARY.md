# PRIVORA — Data Dictionary (`saffron_bank.db`)

Key columns across the 9 verified tables (see `docs/SENSITIVITY_CANDIDATES.md` for sensitivity tags):

- **`branches`**: `branch_code` (PK, VARCHAR(6)), `ifsc` (VARCHAR(11)), `branch_nm`, `addr`, `city`, `state`, `pincode`, `branch_phone`, `branch_email`, `region`, `opened_on` (DATE).
- **`customers`**: `customer_id` (PK, VARCHAR(16)), `cust_nm`, `gender`, `dob_dt` (DATE), `mob_no`, `emailid`, `addr_line1`, `addr_line2`, `city`, `state`, `pincode`, `pita_nm`, `alt_mob`, `occupation`, `segment`, `risk_cat`, `home_branch`, `customer_since` (DATE), `preferred_lang`, `last_login_ts` (TIMESTAMP).
- **`international_customers`**: `customer_id` (PK/FK), `ssn` (VARCHAR(11)), `us_addr`, `us_city`, `us_state`, `us_zip`, `us_phone`, `residency_status`, `fatca_flag`, `tax_form`, `tin_country`, `fatca_reported_on` (DATE).
- **`kyc_records`**: `kyc_id` (PK), `customer_id` (FK), `pan_no` (VARCHAR(10)), `aadhaar_no` (VARCHAR(16)), `ovd_type`, `kyc_status`, `kyc_mode`, `verified_on`, `verified_by`, `next_review_dt`, `kyc_meta` (TEXT).
- **`accounts`**: `account_no` (PK), `customer_id` (FK), `branch_code` (FK), `ifsc`, `acct_type`, `curr_bal` (DECIMAL(15,2)), `open_dt`, `acct_status`, `nominee_nm`, `nominee_rel`, `od_limit_inr`, `int_rate_pct`, `extra_info` (TEXT), `last_txn_dt`.
- **`cards`**: `CARD_REF` (PK), `CUSTOMER_ID` (FK), `LINKED_ACCT` (FK), `CARD_NO` (VARCHAR(19)), `CARD_NETWORK`, `CARD_TYPE`, `CARD_VARIANT`, `NAME_ON_CARD`, `EXP_MM`, `EXP_YYYY`, `CREDIT_LIMIT`, `OUTSTANDING_AMT`, `CARD_STATUS`, `ISSUED_ON`.
- **`loan_applications`**: `app_id` (PK), `customer_id` (FK), `loan_type`, `applied_on`, `amt_requested_inr`, `tenure_mths`, `declared_income_inr`, `employer_nm`, `emp_type`, `credit_score`, `decision`, `sanctioned_amt_inr`, `roi_pct`, `col_7` (VARCHAR(12), ambiguous), `remarks` (TEXT).
- **`support_tickets`**: `ticket_id` (PK), `customer_id` (FK, nullable), `created_ts`, `channel`, `category`, `priority`, `ticket_text` (TEXT), `notes` (TEXT), `status`, `resolved_ts`, `assigned_to`.
- **`transactions`**: `txn_id` (PK), `account_no` (FK), `txn_ts`, `amount_inr` (DECIMAL(15,2)), `dr_cr`, `channel`, `counterparty`, `narration` (TEXT), `ref_no`, `rrn`, `bal_after`, `txn_status`.

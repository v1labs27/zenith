# PRIVORA — Verified Database Schema (`saffron_bank.db`)

## Entity Relationship Diagram

```mermaid
erDiagram
    branches ||--o{ accounts : "branch_code"
    customers ||--o| international_customers : "customer_id"
    customers ||--o{ kyc_records : "customer_id"
    customers ||--o{ accounts : "customer_id"
    customers ||--o{ cards : "CUSTOMER_ID"
    accounts ||--o{ cards : "LINKED_ACCT"
    customers ||--o{ loan_applications : "customer_id"
    customers ||--o{ support_tickets : "customer_id"
    accounts ||--o{ transactions : "account_no"
```

## Table Summary (9 Tables)

1. **`branches`** (60 rows) — PK: `branch_code` (`VARCHAR(6)`). Unique: `ifsc`.
2. **`customers`** (5,000 rows) — PK: `customer_id` (`VARCHAR(16)`).
3. **`international_customers`** (300 rows) — PK/FK: `customer_id` -> `customers.customer_id`.
4. **`kyc_records`** (5,400 rows) — PK: `kyc_id`, FK: `customer_id` -> `customers.customer_id`.
5. **`accounts`** (8,000 rows) — PK: `account_no`, FKs: `customer_id` -> `customers.customer_id`, `branch_code` -> `branches.branch_code`.
6. **`cards`** (6,000 rows) — PK: `CARD_REF` (uppercase column names), FKs: `CUSTOMER_ID` -> `customers.customer_id`, `LINKED_ACCT` -> `accounts.account_no`.
7. **`loan_applications`** (1,500 rows) — PK: `app_id`, FK: `customer_id` -> `customers.customer_id`.
8. **`support_tickets`** (3,000 rows) — PK: `ticket_id`, FK: `customer_id` -> `customers.customer_id` (nullable).
9. **`transactions`** (100,000 rows) — PK: `txn_id`, FK: `account_no` -> `accounts.account_no`.

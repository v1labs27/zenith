# PRIVORA — Phase 01 Dataset Analysis (`B1_Smart_Data_Masking_PII`)

## 1. Dataset Inventory

Official dataset root: `data/source/B1_Smart_Data_Masking_PII/` (Saffron Bank Ltd. synthetic BFSI-01 dataset).
Reference implementation (separate): `data/source/b1-pii-masking-gateway/`.

| Category | Path | Size | Purpose |
| :--- | :--- | :--- | :--- |
| SQLite DB | `sql/sqlite/saffron_bank.db` | 28 MB | Primary ready-to-query SQLite database |
| SQLite Dump | `sql/sqlite/saffron_bank.sql` | 25 MB | SQLite SQL dump |
| PostgreSQL DDL/Data | `sql/postgres/01_schema.sql`, `02_data.sql` | 6.4 KB / 25 MB | PostgreSQL schema & data scripts |
| MySQL DDL/Data | `sql/mysql/01_schema.sql`, `02_data.sql` | 6.3 KB / 25 MB | MySQL schema & data scripts |
| CSV Exports | `data/csv/*.csv` (9 tables + duplicate `support_tickets (2).csv`) | ~21 MB total | Tabular CSV exports |
| Users / Roles | `data/users.csv` | 708 B | Role-to-user mapping (`Admin`, `Support`, `Analyst`) |
| Loader / Infra | `load/load_sqlite.py`, `docker-compose.yml`, `README.md` | — | Setup scripts & documentation |

## 2. Verified Table & Record Counts

Inspected read-only via `sqlite3` (`file:...?mode=ro`):

| Table | Verified Row Count |
| :--- | ---: |
| `branches` | 60 |
| `customers` | 5,000 |
| `international_customers` | 300 |
| `kyc_records` | 5,400 |
| `accounts` | 8,000 |
| `cards` | 6,000 |
| `loan_applications` | 1,500 |
| `support_tickets` | 3,000 |
| `transactions` | 100,000 |
| **Total** | **129,260** |

## 3. Data Quality Findings (Measured)

- **Duplicate CSV artifact**: `data/csv/support_tickets (2).csv` has the exact same SHA-256 (`27f78a9c...`) as `data/csv/support_tickets.csv`.
- **Ambiguous column**: `loan_applications.col_7` (`VARCHAR(12)`, 1,363/1,500 = 90.9% NULL/empty) has a non-descriptive name.
- **High-sparsity columns**: `accounts.extra_info` (95.9% NULL/empty), `customers.alt_mob` (92.3% NULL/empty).
- **Nullable identifiers**: `kyc_records.pan_no` (3.1% NULL), `kyc_records.aadhaar_no` (5.5% NULL), `customers.emailid` (6.7% NULL), `support_tickets.customer_id` (5.1% NULL).
- **Free-text PII risk**: `support_tickets.ticket_text`, `support_tickets.notes`, `transactions.narration`, `loan_applications.remarks`, `kyc_records.kyc_meta`, and `accounts.extra_info` can contain embedded PII.
- **Scale consideration**: `transactions` has 100,000 rows; schema discovery and sample-row analysis must use bounded `LIMIT` queries.

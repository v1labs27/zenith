# PRIVORA — PostgreSQL Provisioning (`privora_dev` & `privora_readonly`)

- **Database**: `privora_dev` initialized from `data/source/B1_Smart_Data_Masking_PII/sql/postgres/01_schema.sql` and `02_data.sql` (9 tables, 129,260 rows).
- **Runtime Role**: `privora_readonly` (`LOGIN`, `NOSUPERUSER`, `NOCREATEDB`, `NOCREATEROLE`, `NOREPLICATION`, `NOBYPASSRLS`, `SELECT` only on `public` tables, `default_transaction_read_only = on`).
- **Configuration**: Stored in gitignored `.env` (`PRIVORA_PG_HOST`, `PRIVORA_PG_PORT`, `PRIVORA_PG_DATABASE`, `PRIVORA_PG_USER`, `PRIVORA_PG_PASSWORD`).

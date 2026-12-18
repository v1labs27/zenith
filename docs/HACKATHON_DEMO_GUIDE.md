# PRIVORA — 5-Minute Hackathon Demo Guide (ZENITH 2K26 BFSI-01)

1. **Start Backend**: `backend/.venv/bin/uvicorn backend.app.api.main:app --host 127.0.0.1 --port 8088`
2. **Start Frontend**: `cd frontend && npm run start` (open http://localhost:3000)
3. **Sign In**: Authenticate via Clerk (`/sign-in`).
4. **Databases & Schema**: Show `sqlite_saffron` and `postgres_privora` in `/databases` and `/schema`.
5. **Sensitivity Catalog**: Show `PII_HIGH` and `FINANCIAL_CONFIDENTIAL` tags in `/catalog`.
6. **Protected Query Execution**: Open `/sql-workspace`, run `SELECT pan_no, aadhaar_no FROM kyc_records LIMIT 5` under `Admin` (`PARTIAL`) vs `Analyst` (`REDACT`), and run `DROP TABLE customers` (`DENIED`).
7. **Audit & Analytics**: Show persisted events in `/audit` and statistics in `/analytics`.

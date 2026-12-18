# PRIVORA — FastAPI v1 API Reference

All `/api/v1/*` endpoints (except `/api/v1/health`) require `Authorization: Bearer <clerk_session_jwt>`.

- `GET /api/v1/health` — Public health check.
- `GET /api/v1/auth/me` — Verified `user_id`, `role`, `authorized_databases`.
- `GET /api/v1/databases` — Approved database identifiers.
- `GET /api/v1/schema?database_id=...` — Normalized schema metadata.
- `POST /api/v1/scan?database_id=...` — Run discovery/detection/classification (`Admin`/`Auditor`).
- `GET /api/v1/catalog?limit=50&offset=0` — Paginated sensitivity catalog.
- `GET /api/v1/policies` — Role-scoped policy rules.
- `POST /api/v1/query/validate` — SQLGlot + Policy validation (no execution).
- `POST /api/v1/query/execute` — Protected read-only execution + dynamic masking + fail-closed audit.
- `GET /api/v1/audit?limit=50` — Bounded audit events.
- `GET /api/v1/analytics` — Audit analytics (`Admin`/`Auditor`).

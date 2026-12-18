# PRIVORA — Deployment Guide (Render + Vercel + Managed PostgreSQL)

## 1. Backend (Render)
- Blueprint: `render.yaml` + `Dockerfile` (`uvicorn backend.app.api.main:app --host 0.0.0.0 --port ${PORT:-8088}`).
- Health check: `GET /api/v1/health`.
- Required env vars: `PRIVORA_HMAC_KEY` (>=16 chars), `CLERK_ISSUER`, `CLERK_JWKS_URL`, `CLERK_AUTHORIZED_PARTIES`, `API_ALLOWED_ORIGINS`, `PRIVORA_PG_HOST`, `PRIVORA_PG_PORT`, `PRIVORA_PG_DATABASE`, `PRIVORA_PG_USER`, `PRIVORA_PG_PASSWORD`.

## 2. Frontend (Vercel)
- Root Directory: `frontend` (`vercel.json`).
- Required env vars: `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY`, `NEXT_PUBLIC_CLERK_SIGN_IN_URL=/sign-in`, `NEXT_PUBLIC_CLERK_SIGN_UP_URL=/sign-up`, `NEXT_PUBLIC_API_BASE_URL=<deployed_backend_url>`.

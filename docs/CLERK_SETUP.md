# PRIVORA — Clerk Dashboard Setup & Configuration

1. Create a Clerk application in the [Clerk Dashboard](https://dashboard.clerk.com/).
2. Copy the **Issuer** (`https://<your-domain>.clerk.accounts.dev`), **JWKS URL**, **Publishable Key**, and **Secret Key** into `.env` (never commit `.env`).
3. Create `config/role_assignments.json` (modeled on `config/role_assignments.example.json`) mapping each Clerk `sub` (`user_...`) to its PRIVORA `Role` (`Admin`, `Support`, `Analyst`, `Auditor`) and `authorized_databases`.
4. Newly authenticated Clerk users without an entry in `config/role_assignments.json` receive `403 FORBIDDEN` (`UNAUTHORIZED_USER`).

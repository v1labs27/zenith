# PRIVORA — RBAC Model (`backend/app/policies/roles.py`)

- **Canonical Roles**: `Admin`, `Support`, `Analyst`, `Auditor`.
- **`UserContext`**: `user_id`, `role`, `auth_context_ref`, `authorized_purpose`, `authorized_databases`, `is_trusted`.
- Untrusted contexts (`is_trusted=False`), unknown roles, or out-of-scope databases are denied (`DENY`).

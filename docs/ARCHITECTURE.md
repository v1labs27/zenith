# PRIVORA — Refined System Architecture

## Deterministic-First Architecture

PRIVORA enforces all security, SQL validation, and masking policies deterministically in `backend/app/`, independent of any AI components:

1. **Database Adapters (`backend/app/adapters/`)**: Read-only connections (`?mode=ro` for SQLite; read-only sessions for PostgreSQL).
2. **Schema Discovery Engine (`backend/app/core/`)**: Extracts tables, columns, types, PKs, FKs, and indexes.
3. **Sample-Row Analysis (`backend/app/detection/`)**: Bounded `LIMIT` sampling (critical for 100k-row `transactions`).
4. **Detection Engine (`backend/app/detection/`)**: Regex, Luhn, Verhoeff, and column-name heuristics.
5. **Classification Engine (`backend/app/classification/`)**: Maps signals to `PII_HIGH`, `FINANCIAL_CONFIDENTIAL`, `NON_SENSITIVE_CANDIDATE`, `UNKNOWN`.
6. **Sensitivity Catalog (`backend/app/schemas/`)**: Persists table/column sensitivity metadata without raw PII.
7. **Role-Based Policy Engine (`backend/app/policies/`)**: Evaluates role (`Admin`, `Support`, `Analyst`), purpose, and blast-radius/drift rules.
8. **SQL Security Engine (`backend/app/security/`)**: `sqlglot`-based AST validation allowing only read-only `SELECT`/`WITH`/`PRAGMA` statements.
9. **Dynamic Masking Engine (`backend/app/masking/`)**: Applies redact, partial, hash, bucket, year-only, and ephemeral RAM tokenization.
10. **Audit Engine (`backend/app/audit/`)**: PII-scrubbed logging (`SafeLogger` pattern) and policy decision audit trail.
11. **Future AI Intelligence Engine (`backend/app/ai/`)**: Reserved, isolated, feature-flagged, fail-closed.

## Workflow

`Query / Scan Request` -> `SQL Security Engine (AST Read-Only Check)` -> `Database Adapter (Read-Only)` -> `Policy Engine (Role + Purpose + Blast Radius)` -> `Detection & Dynamic Masking Engine` -> `Audit Engine (Scrubbed)` -> `Masked Response`.

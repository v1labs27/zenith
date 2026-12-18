# PRIVORA — Decision Log

- **ADR-001** (`docs/decisions/ADR-001-ai-integration-readiness.md`): Reserve `backend/app/ai/` with dependency-free interfaces and feature flags; keep Phase 00–01 strictly deterministic.
- **ADR-002 (Phase 01)**: Use `saffron_bank.db` via SQLite read-only URI (`?mode=ro`) as primary Phase 02 development backend, with PostgreSQL (`sql/postgres/`) as secondary target.
- **ADR-003 (Phase 01)**: Treat `data/source/b1-pii-masking-gateway/` strictly as a reference implementation; build PRIVORA's clean modular architecture in `backend/app/`.

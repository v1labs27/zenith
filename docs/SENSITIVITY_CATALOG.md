# PRIVORA — Sensitivity Catalog (`SensitivityCatalog` & `CatalogRepository`)

- **Persistence**: `data/metadata/privora_catalog.db` (SQLite, outside `data/source/`).
- **Keying**: `qualified_name` (`<engine>://<database_id>/<schema>.<table>.<column>`) prevents collisions and duplicate entries.
- **Capabilities**: Lookup by `qualified_name` or `(table, column)`, filter by `SensitivityTag` or `InformationType`, list `review_required` / `UNKNOWN` columns, stale detection via `schema_fingerprint`, and sanitized JSON export.

# PRIVORA — Column Lineage Resolution (`lineage_resolver.py`)

- Resolves every `SELECT` projection (explicit columns, table/column aliases, joins, safe `*` expansion, and function arguments) to its exact `(source_table, source_column)` in `DatabaseSchema`.
- Rejects unknown tables, unknown aliases, unknown columns, and ambiguous unqualified columns.

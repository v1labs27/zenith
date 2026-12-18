# PRIVORA — Query Context Permissions (`context_analyzer.py` & `engine.py`)

- Tracks `PROJECTION`, `WHERE`, `JOIN`, `GROUP_BY`, `ORDER_BY`, `HAVING`, and `AGGREGATE` usage per source column.
- Any column whose `PolicyDecision.action != ALLOW` (i.e., `PARTIAL`, `REDACT`, `HASH`) is rejected with `RESTRICTED_COLUMN_USAGE` if used outside `PROJECTION`.

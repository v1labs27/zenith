# PRIVORA — SQL Validation Rules

- **Permitted**: Single `SELECT` statements within `QueryLimits` (`max_sql_length=4096`, `max_selected_columns=50`, `max_joins=5`, `max_rows=100`, `max_ast_nodes=500`).
- **Rejected**: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `CREATE`, `ALTER`, `PRAGMA`, `Command`, `Transaction`, `Union`/`Intersect`/`Except`, `Subquery`, `With`/`CTE`, multiple statements, and functions outside `SAFE_FUNCTIONS` (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `COALESCE`, `LOWER`, `UPPER`, `LENGTH`, `TRIM`).

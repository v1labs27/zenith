"""SQLGlot AST parser for SQLite and PostgreSQL dialects."""

from __future__ import annotations

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from backend.app.security.models import QueryLimits, SQLSecurityErrorCode


class SQLParseException(Exception):
    """Sanitized parse error."""

    def __init__(self, code: SQLSecurityErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def parse_sql(sql: str, dialect: str, limits: QueryLimits) -> exp.Expression:
    """Parse a single SQL statement into a SQLGlot AST."""
    stripped = (sql or "").strip()
    if not stripped:
        raise SQLParseException(SQLSecurityErrorCode.INVALID_SQL, "SQL query cannot be empty.")
    if len(stripped) > limits.max_sql_length:
        raise SQLParseException(
            SQLSecurityErrorCode.QUERY_LIMIT_EXCEEDED,
            f"SQL length exceeds maximum of {limits.max_sql_length} characters.",
        )

    glot_dialect = "postgres" if dialect == "postgresql" else "sqlite"
    try:
        statements = sqlglot.parse(stripped, read=glot_dialect)
    except ParseError as exc:
        raise SQLParseException(SQLSecurityErrorCode.INVALID_SQL, "Malformed SQL syntax.") from exc

    statements = [s for s in statements if s is not None]
    if len(statements) == 0:
        raise SQLParseException(SQLSecurityErrorCode.INVALID_SQL, "No valid SQL statement found.")
    if len(statements) > 1:
        raise SQLParseException(
            SQLSecurityErrorCode.MULTIPLE_STATEMENTS,
            "Multiple SQL statements are not permitted.",
        )
    return statements[0]

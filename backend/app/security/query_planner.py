"""Canonical SQL query planner from validated AST."""

from __future__ import annotations

from sqlglot import exp

from backend.app.security.models import QueryLimits


def build_canonical_sql(select_ast: exp.Select, dialect: str, limits: QueryLimits) -> str:
    """Serialize canonical SQL from validated AST with enforced row limit."""
    cloned = select_ast.copy()
    existing_limit = cloned.args.get("limit")
    if existing_limit is None:
        cloned.set("limit", exp.Limit(expression=exp.Literal.number(limits.max_rows)))
    else:
        try:
            val = int(existing_limit.expression.name)
            if val > limits.max_rows:
                cloned.set("limit", exp.Limit(expression=exp.Literal.number(limits.max_rows)))
        except Exception:
            cloned.set("limit", exp.Limit(expression=exp.Literal.number(limits.max_rows)))

    glot_dialect = "postgres" if dialect == "postgresql" else "sqlite"
    return cloned.sql(dialect=glot_dialect)

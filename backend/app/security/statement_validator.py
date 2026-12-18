"""Strict AST-level read-only statement and function validator."""

from __future__ import annotations

from sqlglot import exp

from backend.app.security.function_registry import is_safe_function
from backend.app.security.models import QueryLimits, SQLSecurityErrorCode
from backend.app.security.parser import SQLParseException

_DISALLOWED_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command,
    exp.Pragma,
    exp.Transaction,
    exp.Commit,
    exp.Rollback,
    exp.Union,
    exp.Intersect,
    exp.Except,
    exp.Subquery,
    exp.With,
    exp.CTE,
)


def validate_ast(ast: exp.Expression, limits: QueryLimits) -> exp.Select:
    """Validate that the AST is a single safe SELECT statement within limits."""
    if not isinstance(ast, exp.Select):
        raise SQLParseException(
            SQLSecurityErrorCode.UNSUPPORTED_STATEMENT,
            f"Only SELECT statements are permitted (got {type(ast).__name__}).",
        )

    nodes = list(ast.walk())
    if len(nodes) > limits.max_ast_nodes:
        raise SQLParseException(
            SQLSecurityErrorCode.QUERY_LIMIT_EXCEEDED,
            f"AST complexity ({len(nodes)} nodes) exceeds limit ({limits.max_ast_nodes}).",
        )

    for node in nodes:
        if isinstance(node, _DISALLOWED_NODES):
            raise SQLParseException(
                SQLSecurityErrorCode.UNSUPPORTED_STATEMENT,
                f"Unsupported or prohibited SQL construct: {type(node).__name__}.",
            )
        if isinstance(node, exp.Anonymous):
            func_name = node.name or ""
            if not is_safe_function(func_name):
                raise SQLParseException(
                    SQLSecurityErrorCode.UNSUPPORTED_FUNCTION,
                    f"SQL function {func_name!r} is not in the safe allowlist.",
                )
        elif isinstance(node, exp.Func):
            func_name = node.sql_name()
            if not is_safe_function(func_name):
                raise SQLParseException(
                    SQLSecurityErrorCode.UNSUPPORTED_FUNCTION,
                    f"SQL function {func_name!r} is not in the safe allowlist.",
                )

    joins = list(ast.find_all(exp.Join))
    if len(joins) > limits.max_joins:
        raise SQLParseException(
            SQLSecurityErrorCode.QUERY_LIMIT_EXCEEDED,
            f"Join count ({len(joins)}) exceeds maximum ({limits.max_joins}).",
        )

    return ast

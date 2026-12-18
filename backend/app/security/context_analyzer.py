"""Query context analyzer tracking PROJECTION, WHERE, JOIN, GROUP_BY, ORDER_BY, HAVING, AGGREGATE."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Set

from sqlglot import exp

from backend.app.schemas.database import DatabaseSchema
from backend.app.security.models import ColumnUsageContext, SQLSecurityErrorCode
from backend.app.security.parser import SQLParseException


def analyze_contexts(
    select_ast: exp.Select,
    schema: DatabaseSchema,
    resolved_tables: List[str],
    alias_to_table: Dict[str, str],
) -> List[ColumnUsageContext]:
    """Identify how each source column participates in the query."""
    table_map = {t.name: {c.name for c in t.columns} for t in schema.tables}
    usage: Dict[tuple[str, str], Set[str]] = defaultdict(set)

    def _add_cols(node: exp.Expression | None, ctx_name: str) -> None:
        if node is None:
            return
        for col in node.find_all(exp.Column):
            cname = col.name
            qual = col.table
            if qual and qual in alias_to_table:
                tname = alias_to_table[qual]
            else:
                matches = [t for t in resolved_tables if cname in table_map.get(t, set())]
                if len(matches) != 1:
                    raise SQLParseException(
                        SQLSecurityErrorCode.AMBIGUOUS_COLUMN if len(matches) > 1 else SQLSecurityErrorCode.UNKNOWN_COLUMN,
                        f"Cannot uniquely resolve column {cname!r} in {ctx_name}.",
                    )
                tname = matches[0]
            if cname not in table_map.get(tname, set()):
                raise SQLParseException(
                    SQLSecurityErrorCode.UNKNOWN_COLUMN,
                    f"Unknown column {tname}.{cname} in {ctx_name}.",
                )
            usage[(tname, cname)].add(ctx_name)

    for proj in select_ast.expressions:
        if isinstance(proj, exp.Star):
            for t in resolved_tables:
                for c in table_map[t]:
                    usage[(t, c)].add("PROJECTION")
        else:
            _add_cols(proj, "PROJECTION")
            for agg in proj.find_all(exp.AggFunc):
                _add_cols(agg, "AGGREGATE")

    _add_cols(select_ast.args.get("where"), "WHERE")
    for j in select_ast.find_all(exp.Join):
        _add_cols(j.args.get("on"), "JOIN")
    _add_cols(select_ast.args.get("group"), "GROUP_BY")
    _add_cols(select_ast.args.get("having"), "HAVING")
    _add_cols(select_ast.args.get("order"), "ORDER_BY")

    return [
        ColumnUsageContext(table_name=t, column_name=c, contexts=sorted(ctxs))
        for (t, c), ctxs in sorted(usage.items())
    ]

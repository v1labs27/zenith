"""Source-column lineage resolver using Phase 02 DatabaseSchema."""

from __future__ import annotations

from typing import Dict, List, Tuple

from sqlglot import exp

from backend.app.schemas.database import DatabaseSchema
from backend.app.security.models import ColumnLineage, QueryLimits, SQLSecurityErrorCode
from backend.app.security.parser import SQLParseException


def resolve_lineage(
    select_ast: exp.Select,
    schema: DatabaseSchema,
    limits: QueryLimits,
) -> Tuple[List[str], Dict[str, str], List[ColumnLineage]]:
    """Resolve tables, aliases, and output column lineage against DatabaseSchema."""
    table_map = {t.name: [c.name for c in t.columns] for t in schema.tables}
    alias_to_table: Dict[str, str] = {}
    resolved_tables: List[str] = []

    for tbl in select_ast.find_all(exp.Table):
        tname = tbl.name
        if tname not in table_map:
            raise SQLParseException(
                SQLSecurityErrorCode.UNAUTHORIZED_SCOPE,
                f"Unknown or unauthorized table: {tname!r}.",
            )
        if tname not in resolved_tables:
            resolved_tables.append(tname)
        alias = tbl.alias or tname
        alias_to_table[alias] = tname

    if not resolved_tables:
        raise SQLParseException(
            SQLSecurityErrorCode.INVALID_SQL,
            "Query must reference at least one valid table.",
        )

    def _resolve_col(col_node: exp.Column) -> Tuple[str, str]:
        cname = col_node.name
        qualifier = col_node.table
        if qualifier:
            if qualifier not in alias_to_table:
                raise SQLParseException(
                    SQLSecurityErrorCode.UNKNOWN_COLUMN,
                    f"Unknown table alias {qualifier!r} for column {cname!r}.",
                )
            tname = alias_to_table[qualifier]
            if cname not in table_map[tname]:
                raise SQLParseException(
                    SQLSecurityErrorCode.UNKNOWN_COLUMN,
                    f"Unknown column {tname}.{cname}.",
                )
            return tname, cname

        matches = [t for t in resolved_tables if cname in table_map[t]]
        if len(matches) == 0:
            raise SQLParseException(
                SQLSecurityErrorCode.UNKNOWN_COLUMN,
                f"Unknown column {cname!r}.",
            )
        if len(matches) > 1:
            raise SQLParseException(
                SQLSecurityErrorCode.AMBIGUOUS_COLUMN,
                f"Ambiguous column {cname!r} present in multiple tables.",
            )
        return matches[0], cname

    lineage: List[ColumnLineage] = []
    pos = 0
    for proj in select_ast.expressions:
        if isinstance(proj, exp.Star):
            for tname in resolved_tables:
                for cname in table_map[tname]:
                    lineage.append(
                        ColumnLineage(
                            output_name=cname,
                            source_table=tname,
                            source_column=cname,
                            qualified_name=f"{schema.engine}://{schema.database_id}/default.{tname}.{cname}",
                            position=pos,
                        )
                    )
                    pos += 1
            continue

        target = proj.this if isinstance(proj, exp.Alias) else proj
        out_name = proj.alias_or_name

        if isinstance(target, exp.Column):
            tname, cname = _resolve_col(target)
            lineage.append(
                ColumnLineage(
                    output_name=out_name,
                    source_table=tname,
                    source_column=cname,
                    qualified_name=f"{schema.engine}://{schema.database_id}/default.{tname}.{cname}",
                    position=pos,
                )
            )
            pos += 1
        else:
            # Function/aggregate expression: resolve all referenced columns
            cols = list(target.find_all(exp.Column))
            for c in cols:
                tname, cname = _resolve_col(c)
                lineage.append(
                    ColumnLineage(
                        output_name=out_name,
                        source_table=tname,
                        source_column=cname,
                        qualified_name=f"{schema.engine}://{schema.database_id}/default.{tname}.{cname}",
                        position=pos,
                    )
                )
            pos += 1

    if len(lineage) > limits.max_selected_columns:
        raise SQLParseException(
            SQLSecurityErrorCode.QUERY_LIMIT_EXCEEDED,
            f"Selected columns ({len(lineage)}) exceed maximum ({limits.max_selected_columns}).",
        )

    return resolved_tables, alias_to_table, lineage

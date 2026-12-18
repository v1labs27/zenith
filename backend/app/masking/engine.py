"""DynamicMaskingEngine transforming bounded raw rows using ValidatedQueryPlan."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Tuple

from backend.app.masking.registry import apply_masking_action
from backend.app.policies.actions import PolicyAction
from backend.app.security.models import ValidatedQueryPlan


class DynamicMaskingEngine:
    """Applies position-bound, lineage-verified masking to raw query results."""

    def mask_results(
        self,
        plan: ValidatedQueryPlan,
        result_columns: List[str],
        raw_rows: List[Tuple[Any, ...]],
    ) -> Tuple[List[Dict[str, Any]], Dict[str, int], int]:
        if not plan.approved:
            raise ValueError("Cannot mask results for an unapproved query plan.")

        if len(result_columns) != len(plan.lineage):
            raise ValueError(
                f"Result column count ({len(result_columns)}) does not match validated lineage ({len(plan.lineage)})."
            )

        decision_map = {(d.table_name, d.column_name): d for d in plan.decisions}
        pos_decisions = []
        for lin in plan.lineage:
            dec = decision_map.get((lin.source_table, lin.source_column))
            if dec is None:
                raise ValueError(
                    f"Missing policy decision for {lin.source_table}.{lin.source_column}."
                )
            if not dec.access_permitted or dec.action == PolicyAction.DENY:
                raise ValueError(
                    f"Denied column {lin.source_table}.{lin.source_column} cannot be masked."
                )
            pos_decisions.append((lin, dec))

        action_counts: Counter[str] = Counter()
        protected_rows: List[Dict[str, Any]] = []
        total_cells = 0

        for row in raw_rows:
            if len(row) != len(pos_decisions):
                raise ValueError("Row length mismatch against validated column count.")
            out_row: Dict[str, Any] = {}
            for idx, (lin, dec) in enumerate(pos_decisions):
                domain = f"{plan.database_id}.{lin.source_table}.{lin.source_column}"
                masked_val = apply_masking_action(
                    value=row[idx],
                    action=dec.action,
                    info_type=dec.info_type,
                    domain=domain,
                    params=dec.masking_params,
                )
                col_key = result_columns[idx]
                if col_key in out_row:
                    col_key = f"{col_key}_{idx}"
                out_row[col_key] = masked_val
                action_counts[dec.action.value] += 1
                total_cells += 1
            protected_rows.append(out_row)

        return protected_rows, dict(action_counts), total_cells

"""Financial context detector combining column semantics, data types, and table context."""

from __future__ import annotations

from typing import List

from backend.app.detection.base import DetectionContext, DetectorOutput
from backend.app.detection.metadata_detector import normalize_column_name
from backend.app.schemas.detection import EvidenceItem, InformationType

_NUMERIC_TYPE_HINTS = ("DECIMAL", "NUMERIC", "FLOAT", "REAL", "DOUBLE", "INT")


class FinancialContextDetector:
    """Detects financial attributes using column, type, and table context."""

    name = "context_detector"
    method = "context"

    def analyze(self, ctx: DetectionContext) -> DetectorOutput:
        norm_col = normalize_column_name(ctx.column.name)
        norm_tbl = normalize_column_name(ctx.table.name)
        dtype = ctx.column.data_type.upper()
        is_numeric = any(h in dtype for h in _NUMERIC_TYPE_HINTS)

        if not is_numeric:
            return DetectorOutput(evidence=[], pattern_match_counts={}, validations=[])

        evidence: List[EvidenceItem] = []
        if any(k in norm_col for k in ("curr_bal", "bal_after", "balance")):
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=InformationType.ACCOUNT_BALANCE,
                    weight=0.75,
                    summary=f"Numeric column '{ctx.column.name}' in '{ctx.table.name}' indicates account balance.",
                )
            )
        elif "amount" in norm_col or "amt_inr" == norm_col:
            info_type = (
                InformationType.LOAN_AMOUNT
                if "loan" in norm_tbl or "sanctioned" in norm_col or "requested" in norm_col
                else InformationType.TRANSACTION_AMOUNT
            )
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=info_type,
                    weight=0.75,
                    summary=f"Numeric column '{ctx.column.name}' in '{ctx.table.name}' indicates {info_type.value}.",
                )
            )
        elif "income" in norm_col:
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=InformationType.INCOME,
                    weight=0.75,
                    summary=f"Numeric column '{ctx.column.name}' indicates declared income.",
                )
            )
        elif "credit_limit" in norm_col or "od_limit" in norm_col:
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=InformationType.CREDIT_LIMIT,
                    weight=0.75,
                    summary=f"Numeric column '{ctx.column.name}' indicates credit/overdraft limit.",
                )
            )

        return DetectorOutput(evidence=evidence, pattern_match_counts={}, validations=[])

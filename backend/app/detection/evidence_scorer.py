"""Deterministic, bounded heuristic evidence scorer."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

from backend.app.schemas.detection import EvidenceItem, InformationType, ValidationSummary


def aggregate_evidence(
    evidence_items: List[EvidenceItem],
    validations: List[ValidationSummary],
    non_null_count: int,
) -> Tuple[InformationType, List[InformationType], float, List[str], bool, str]:
    """Aggregate detector evidence into a bounded [0.0, 1.0] heuristic score."""
    if not evidence_items:
        review = non_null_count == 0
        return (
            InformationType.UNKNOWN,
            [InformationType.UNKNOWN],
            0.0,
            [],
            review,
            "No deterministic metadata, regex, or context evidence matched; requires review.",
        )

    scores: Dict[InformationType, float] = defaultdict(float)
    for item in evidence_items:
        scores[item.information_type] += item.weight

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    primary_type = ranked[0][0]
    candidate_types = [t for t, _ in ranked]
    raw_score = ranked[0][1]

    conflicts: List[str] = []
    for v in validations:
        if v.invalid_count > 0 and v.valid_count == 0:
            conflicts.append(
                f"{v.validator_name}: {v.invalid_count}/{v.checked_count} samples failed checksum (synthetic or non-standard)."
            )

    if len(candidate_types) > 1 and ranked[1][1] >= 0.4:
        conflicts.append(
            f"Multiple competing candidates: {', '.join(t.value for t in candidate_types[:3])}."
        )

    bounded_score = round(max(0.0, min(1.0, raw_score)), 3)
    review_required = bool(conflicts) or bounded_score < 0.45
    explanation = "; ".join(item.summary for item in evidence_items[:4])
    return primary_type, candidate_types, bounded_score, conflicts, review_required, explanation

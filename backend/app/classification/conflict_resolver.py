"""Conservative conflict resolution for overlapping and ambiguous sensitivity tags."""

from __future__ import annotations

from typing import List, Tuple

from backend.app.classification.rules import TAG_PRECEDENCE
from backend.app.classification.taxonomy import (
    ClassificationStatus,
    EvidenceStrength,
    SensitivityTag,
)


def resolve_sensitivity_conflicts(
    candidate_tags: List[SensitivityTag],
    strength: EvidenceStrength,
    detection_review_required: bool,
    conflicting_evidence: List[str],
) -> Tuple[SensitivityTag, List[SensitivityTag], bool, ClassificationStatus]:
    """Select conservative primary sensitivity while preserving all applicable tags."""
    unique_tags: List[SensitivityTag] = []
    for tag in candidate_tags:
        if tag not in unique_tags:
            unique_tags.append(tag)

    if not unique_tags:
        unique_tags = [SensitivityTag.UNKNOWN]

    primary = unique_tags[0]
    for p in TAG_PRECEDENCE:
        if p in unique_tags:
            primary = p
            break

    review_required = (
        detection_review_required
        or bool(conflicting_evidence)
        or strength in {EvidenceStrength.WEAK, EvidenceStrength.INSUFFICIENT}
        or primary == SensitivityTag.UNKNOWN
    )
    status = (
        ClassificationStatus.REVIEW_REQUIRED
        if review_required
        else ClassificationStatus.CLASSIFIED
    )
    return primary, unique_tags, review_required, status

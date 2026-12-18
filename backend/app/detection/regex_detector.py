"""Regex and checksum-based structured value detector."""

from __future__ import annotations

from collections import Counter
from typing import Dict, List

from backend.app.detection.base import DetectionContext, DetectorOutput
from backend.app.detection.patterns import COMPILED_PATTERNS, MAX_INPUT_LEN
from backend.app.schemas.detection import EvidenceItem, InformationType, ValidationSummary


class RegexValueDetector:
    """Detects structured identifiers in bounded non-null sample values."""

    name = "regex_detector"
    method = "regex"

    def analyze(self, ctx: DetectionContext) -> DetectorOutput:
        non_null = [str(v)[:MAX_INPUT_LEN] for v in ctx.sample_values if v is not None and str(v).strip() != ""]
        if not non_null:
            return DetectorOutput(evidence=[], pattern_match_counts={}, validations=[])

        match_counts: Counter[str] = Counter()
        type_hits: Counter[InformationType] = Counter()
        val_stats: Dict[str, List[int]] = {}  # name -> [checked, valid, invalid]

        for val in non_null:
            for spec in COMPILED_PATTERNS:
                if spec.regex.search(val):
                    match_counts[spec.name] += 1
                    type_hits[spec.info_type] += 1
                    if spec.validator is not None:
                        stats = val_stats.setdefault(spec.name, [0, 0, 0])
                        stats[0] += 1
                        if spec.validator(val):
                            stats[1] += 1
                        else:
                            stats[2] += 1

        evidence: List[EvidenceItem] = []
        for info_type, count in type_hits.items():
            ratio = count / len(non_null)
            weight = round(min(0.55, 0.15 + 0.40 * ratio), 3)
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=info_type,
                    weight=weight,
                    summary=f"Matched {count}/{len(non_null)} non-null samples for {info_type.value}.",
                )
            )

        validations = [
            ValidationSummary(
                validator_name=name,
                checked_count=s[0],
                valid_count=s[1],
                invalid_count=s[2],
            )
            for name, s in val_stats.items()
        ]
        return DetectorOutput(
            evidence=evidence,
            pattern_match_counts=dict(match_counts),
            validations=validations,
        )

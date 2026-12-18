"""Free-text embedded PII detector for unstructured/semi-structured text columns."""

from __future__ import annotations

from collections import Counter
from typing import List

from backend.app.detection.base import DetectionContext, DetectorOutput
from backend.app.detection.metadata_detector import normalize_column_name
from backend.app.detection.patterns import COMPILED_PATTERNS, MAX_INPUT_LEN
from backend.app.schemas.detection import EvidenceItem, InformationType

_TEXT_COL_HINTS = ("text", "notes", "remarks", "narration", "meta", "extra_info", "description")


class FreeTextDetector:
    """Detects embedded structured PII inside free-text columns."""

    name = "text_detector"
    method = "free_text"

    def analyze(self, ctx: DetectionContext) -> DetectorOutput:
        norm_col = normalize_column_name(ctx.column.name)
        is_text_col = "TEXT" in ctx.column.data_type.upper() or any(h in norm_col for h in _TEXT_COL_HINTS)
        if not is_text_col:
            return DetectorOutput(evidence=[], pattern_match_counts={}, validations=[])

        non_null = [str(v)[:MAX_INPUT_LEN] for v in ctx.sample_values if v is not None and str(v).strip() != ""]
        if not non_null:
            return DetectorOutput(evidence=[], pattern_match_counts={}, validations=[])

        embedded_counts: Counter[str] = Counter()
        for val in non_null:
            for spec in COMPILED_PATTERNS:
                if spec.info_type == InformationType.DATE_OF_BIRTH:
                    continue
                matches = spec.regex.findall(val)
                if matches:
                    embedded_counts[spec.name] += len(matches)

        evidence: List[EvidenceItem] = []
        if embedded_counts:
            total_hits = sum(embedded_counts.values())
            evidence.append(
                EvidenceItem(
                    detector_name=self.name,
                    method=self.method,
                    information_type=InformationType.EMBEDDED_PII,
                    weight=0.70,
                    summary=f"Detected {total_hits} embedded PII pattern(s) in free-text column '{ctx.column.name}'.",
                )
            )
        return DetectorOutput(evidence=evidence, pattern_match_counts=dict(embedded_counts), validations=[])

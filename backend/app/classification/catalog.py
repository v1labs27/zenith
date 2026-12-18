"""Centralized Sensitivity Catalog with read-only policy-engine query methods."""

from __future__ import annotations

import json
from typing import Dict, List, Optional

from backend.app.classification.models import ColumnClassification
from backend.app.classification.taxonomy import ClassificationStatus, SensitivityTag
from backend.app.schemas.detection import InformationType


class SensitivityCatalog:
    """In-memory view of classified columns with lookup, filtering, and sanitized export."""

    def __init__(
        self,
        classifications: List[ColumnClassification] | None = None,
        catalog_version: str = "1.0.0",
    ) -> None:
        self.catalog_version = catalog_version
        self._items: Dict[str, ColumnClassification] = {}
        for item in classifications or []:
            self._items[item.qualified_name] = item

    def upsert_all(self, items: List[ColumnClassification]) -> None:
        for item in items:
            self._items[item.qualified_name] = item

    def get_column(self, qualified_name: str) -> Optional[ColumnClassification]:
        return self._items.get(qualified_name)

    def find_column(self, table_name: str, column_name: str) -> Optional[ColumnClassification]:
        for item in self._items.values():
            if item.table_name == table_name and item.column_name == column_name:
                return item
        return None

    def filter_by_sensitivity(self, tag: SensitivityTag) -> List[ColumnClassification]:
        return [c for c in self._items.values() if tag in c.sensitivity_tags]

    def filter_by_info_type(self, info_type: InformationType) -> List[ColumnClassification]:
        return [
            c
            for c in self._items.values()
            if c.primary_info_type == info_type or info_type in c.additional_info_types
        ]

    def list_review_required(self) -> List[ColumnClassification]:
        return [c for c in self._items.values() if c.review_required]

    def list_unknown(self) -> List[ColumnClassification]:
        return [c for c in self._items.values() if c.primary_sensitivity == SensitivityTag.UNKNOWN]

    def mark_stale_if_schema_changed(self, current_fingerprints: Dict[str, str]) -> int:
        stale_count = 0
        for qname, fp in current_fingerprints.items():
            item = self._items.get(qname)
            if item is not None and item.schema_fingerprint != fp:
                item.status = ClassificationStatus.STALE
                item.review_required = True
                stale_count += 1
        return stale_count

    def to_sanitized_json(self) -> str:
        payload = {
            "catalog_version": self.catalog_version,
            "total_columns": len(self._items),
            "columns": [c.model_dump(mode="json") for c in self._items.values()],
        }
        return json.dumps(payload, indent=2)

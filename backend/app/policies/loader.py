"""Safe, atomic policy configuration loader."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from backend.app.policies.models import PolicyConfig
from backend.app.policies.validator import validate_policy_config


class PolicyLoader:
    """Loads and atomically activates validated PolicyConfig versions."""

    def __init__(self, config_path: Path) -> None:
        self.config_path = Path(config_path)
        self._active: Optional[PolicyConfig] = None

    def load(self) -> PolicyConfig:
        raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        cfg = PolicyConfig.model_validate(raw)
        validate_policy_config(cfg)
        self._active = cfg
        return cfg

    def reload(self) -> PolicyConfig:
        """Reload policy; if validation fails, keep previous active policy intact."""
        raw = json.loads(self.config_path.read_text(encoding="utf-8"))
        cfg = PolicyConfig.model_validate(raw)
        validate_policy_config(cfg)
        self._active = cfg
        return cfg

    @property
    def active_config(self) -> Optional[PolicyConfig]:
        return self._active

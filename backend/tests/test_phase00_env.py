"""Phase 00 environment and dependency verification tests."""

import sqlite3


def test_core_dependencies_importable():
    import fastapi
    import pydantic
    import sqlalchemy
    import sqlglot
    import uvicorn
    import pytest

    assert fastapi.__version__
    assert pydantic.__version__
    assert sqlalchemy.__version__
    assert sqlglot.__version__
    assert uvicorn.__version__
    assert pytest.__version__


def test_ai_interfaces_phase00_defaults():
    from backend.app.ai.interfaces import AIFeatureFlags, DetectionMethod

    flags = AIFeatureFlags()
    assert flags.ai_classification_enabled is False
    assert flags.ai_risk_scoring_enabled is False
    assert flags.ai_anomaly_detection_enabled is False
    assert flags.ai_policy_recommendations_enabled is False
    assert flags.ai_ner_enabled is False
    assert flags.external_ai_transmission_authorized is False
    assert DetectionMethod.REGEX.value == "regex"


def test_in_memory_sqlite():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("SELECT 1")
    assert cur.fetchone() == (1,)
    conn.close()

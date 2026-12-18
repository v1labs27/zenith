"""Validated database configuration loaded from environment variables."""

from __future__ import annotations

import os
from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class DatabaseEngine(str, Enum):
    """Supported and extensible database engines."""

    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"  # Reserved for future extensibility


class DatabaseConfig(BaseModel):
    """Validated configuration for read-only database connectivity."""

    engine: DatabaseEngine = Field(default=DatabaseEngine.SQLITE)
    sqlite_path: Optional[Path] = Field(default=None)
    pg_host: str = Field(default="localhost")
    pg_port: int = Field(default=5432, ge=1, le=65535)
    pg_database: Optional[str] = Field(default=None)
    pg_user: Optional[str] = Field(default=None)
    pg_password: Optional[str] = Field(default=None, repr=False)
    connect_timeout_seconds: int = Field(default=5, ge=1, le=120)
    query_timeout_ms: int = Field(default=5000, ge=100, le=300000)
    sample_limit: int = Field(default=50, ge=1, le=1000)

    @field_validator("sqlite_path", mode="before")
    @classmethod
    def _coerce_path(cls, v: object) -> Optional[Path]:
        if v is None or str(v).strip() == "":
            return None
        return Path(str(v))

    @model_validator(mode="after")
    def _validate_engine_settings(self) -> "DatabaseConfig":
        if self.engine == DatabaseEngine.SQLITE:
            if self.sqlite_path is None:
                raise ValueError("sqlite_path is required when engine='sqlite'")
        elif self.engine == DatabaseEngine.POSTGRESQL:
            if not self.pg_database or not self.pg_user:
                raise ValueError("pg_database and pg_user are required when engine='postgresql'")
        return self

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Load configuration from environment variables without hardcoded credentials."""
        engine_raw = os.getenv("PRIVORA_DB_ENGINE", "sqlite").strip().lower()
        return cls(
            engine=DatabaseEngine(engine_raw),
            sqlite_path=os.getenv("PRIVORA_SQLITE_PATH"),
            pg_host=os.getenv("PRIVORA_PG_HOST", "localhost"),
            pg_port=int(os.getenv("PRIVORA_PG_PORT", "5432")),
            pg_database=os.getenv("PRIVORA_PG_DATABASE"),
            pg_user=os.getenv("PRIVORA_PG_USER"),
            pg_password=os.getenv("PRIVORA_PG_PASSWORD"),
            connect_timeout_seconds=int(os.getenv("PRIVORA_DB_CONNECT_TIMEOUT", "5")),
            query_timeout_ms=int(os.getenv("PRIVORA_DB_QUERY_TIMEOUT_MS", "5000")),
            sample_limit=int(os.getenv("PRIVORA_SAMPLE_LIMIT", "50")),
        )

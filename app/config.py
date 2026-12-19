"""Configuration management driven by environment variables.

All variables use the ``AGTD_`` prefix, e.g. ``AGTD_DATABASE_URL``.
Precedence (highest first): real environment variables, then the ``.env`` file,
then built-in defaults.

Security notes:
- ``database_url`` may contain a password, so it is excluded from ``repr``.
- Validation errors never echo the offending values.
"""

import os
from collections.abc import Mapping
from functools import lru_cache
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

ENV_PREFIX = "AGTD_"

Environment = Literal["development", "testing", "production"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
LogFormat = Literal["text", "json"]

ALLOWED_DATABASE_SCHEMES = (
    "sqlite",
    "postgresql",
    "postgresql+psycopg",
    "postgresql+psycopg2",
)


class ConfigError(Exception):
    """Raised when configuration is missing or invalid. Never contains secret values."""


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    environment: Environment = "development"
    database_url: str = Field(default="sqlite:///./data/agtd.db", repr=False)
    db_auto_create: bool = True
    log_level: LogLevel = "INFO"
    log_format: LogFormat = "text"
    log_file: str | None = None

    @field_validator("environment", "log_format", mode="before")
    @classmethod
    def _lower(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper(cls, value):
        return value.strip().upper() if isinstance(value, str) else value

    @field_validator("log_file", mode="before")
    @classmethod
    def _empty_to_none(cls, value):
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("database_url")
    @classmethod
    def _check_database_url(cls, value: str) -> str:
        value = value.strip()
        if "://" not in value:
            raise ValueError("must be a URL such as sqlite:///./data/agtd.db")
        scheme = value.split("://", 1)[0].lower()
        if scheme not in ALLOWED_DATABASE_SCHEMES:
            raise ValueError("unsupported database scheme; allowed: " + ", ".join(ALLOWED_DATABASE_SCHEMES))
        return value

    @property
    def database_type(self) -> str:
        """Backend name only (e.g. 'sqlite', 'postgresql'). Safe to expose."""
        return self.database_url.split("://", 1)[0].split("+", 1)[0].lower()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @classmethod
    def from_env(
        cls,
        environ: Mapping[str, str] | None = None,
        env_file: str | os.PathLike[str] | None = ".env",
    ) -> "Settings":
        """Build settings from a .env file (optional) overlaid with real environment variables.

        Empty values are treated as unset. Raises ConfigError on invalid values.
        """
        merged: dict[str, str] = {}
        if env_file is not None:
            path = Path(env_file)
            if path.is_file():
                merged.update({k: v for k, v in dotenv_values(path).items() if v is not None})
        merged.update(os.environ if environ is None else environ)

        raw: dict[str, str] = {}
        for field_name in cls.model_fields:
            value = merged.get(ENV_PREFIX + field_name.upper())
            if value is not None and value.strip() != "":
                raw[field_name] = value

        try:
            return cls(**raw)
        except ValidationError as exc:
            problems = "; ".join(
                f"{ENV_PREFIX}{'.'.join(str(p) for p in err['loc']).upper()}: {err['msg']}"
                for err in exc.errors()
            )
            # 'from None' keeps the original error (which holds input values) out of tracebacks.
            raise ConfigError(f"Invalid configuration: {problems}") from None


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Process-wide settings, loaded once from the environment."""
    return Settings.from_env()

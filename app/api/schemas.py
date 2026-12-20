"""Response models. They define exactly what the API may expose (no secrets, no raw config)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    version: str
    database: Literal["connected", "unavailable"]
    timestamp: datetime
    environment: str


class SystemInfoResponse(BaseModel):
    project_name: str
    current_phase: str
    architecture_version: str
    enabled_modules: list[str]
    database_type: str

"""Shared FastAPI dependencies. Settings and engine are created once, during app startup."""

from fastapi import Request
from sqlalchemy.engine import Engine

from app.config import Settings


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_engine(request: Request) -> Engine:
    engine = getattr(request.app.state, "engine", None)
    if engine is None:
        raise RuntimeError("Database engine is not initialised (application lifespan did not run).")
    return engine

"""Application factory.

Run with:  uvicorn app.main:create_app --factory
(a factory avoids reading configuration as a side effect of importing this module).
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import health, ui
from app.api import v1
from app.config import Settings, get_settings
from app.db.init_db import init_db
from app.db.session import build_engine
from app.logging_config import get_logger, setup_logging
from app.meta import APP_VERSION, PROJECT_NAME


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    setup_logging(settings)
    logger = get_logger("app")

    engine = build_engine(settings.database_url)
    app.state.engine = engine
    if settings.db_auto_create:
        init_db(engine)

    logger.info(
        "Application started: version=%s environment=%s database=%s",
        APP_VERSION,
        settings.environment,
        settings.database_type,
    )
    try:
        yield
    finally:
        engine.dispose()
        app.state.engine = None
        logger.info("Application stopped")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings if settings is not None else get_settings()
    docs_enabled = not settings.is_production
    app = FastAPI(
        title=PROJECT_NAME,
        version=APP_VERSION,
        lifespan=lifespan,
        docs_url="/docs" if docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.settings = settings
    app.state.engine = None
    app.include_router(health.router)
    app.include_router(v1.router)
    app.include_router(ui.router)
    app.mount("/ui", StaticFiles(directory=ui.WEB_DIR), name="ui")
    return app

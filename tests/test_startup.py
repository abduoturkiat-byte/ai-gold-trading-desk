import logging

import pytest

from app.config import ConfigError, Settings
from tests._requires import requires_api

pytestmark = requires_api


def test_app_starts_and_exposes_expected_routes(client):
    # Read paths from the OpenAPI schema: newer FastAPI wraps included routers in objects
    # that have no '.path', so iterating app.routes is not portable across versions.
    paths = set(client.get("/openapi.json").json()["paths"])
    assert "/health" in paths
    assert "/api/v1/system/info" in paths
    assert client.app.title == "AI Gold Trading Desk"


def test_startup_initialises_database_tables(settings):
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine, inspect

    from app.main import create_app

    with TestClient(create_app(settings)):
        pass
    eng = create_engine(settings.database_url)
    try:
        assert "market_candles" in inspect(eng).get_table_names()
    finally:
        eng.dispose()


def test_startup_skips_table_creation_when_auto_create_is_off(tmp_path):
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine, inspect

    from app.main import create_app

    cfg = Settings(
        environment="testing", database_url=f"sqlite:///{tmp_path / 'off.db'}", db_auto_create=False
    )
    with TestClient(create_app(cfg)) as client:
        assert client.get("/health").status_code == 200  # connectivity works, schema is not created
    eng = create_engine(cfg.database_url)
    try:
        assert inspect(eng).get_table_names() == []
    finally:
        eng.dispose()


def test_startup_is_logged_without_secrets(settings, caplog):
    from fastapi.testclient import TestClient

    from app.main import create_app

    with caplog.at_level(logging.INFO, logger="agtd"):
        with TestClient(create_app(settings)):
            pass
    assert "Application started" in caplog.text
    assert settings.database_url not in caplog.text
    assert "test.db" not in caplog.text


def test_docs_enabled_outside_production_and_disabled_in_production(tmp_path):
    from fastapi.testclient import TestClient

    from app.main import create_app

    url = f"sqlite:///{tmp_path / 'd.db'}"
    with TestClient(create_app(Settings(environment="testing", database_url=url))) as c:
        assert c.get("/docs").status_code == 200
    with TestClient(create_app(Settings(environment="production", database_url=url))) as c:
        assert c.get("/docs").status_code == 404
        assert c.get("/openapi.json").status_code == 404


def test_invalid_configuration_prevents_app_creation(monkeypatch):
    from app.config import get_settings
    from app.main import create_app

    monkeypatch.setenv("AGTD_LOG_LEVEL", "LOUD")
    get_settings.cache_clear()
    try:
        with pytest.raises(ConfigError):
            create_app()
    finally:
        get_settings.cache_clear()

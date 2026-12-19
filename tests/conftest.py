import os

import pytest

from app.config import Settings


@pytest.fixture(autouse=True)
def _isolated_environment(monkeypatch):
    """No AGTD_* variable from the host may leak into a test."""
    for key in list(os.environ):
        if key.startswith("AGTD_"):
            monkeypatch.delenv(key, raising=False)


@pytest.fixture(autouse=True)
def _reset_logging():
    from app.logging_config import reset_logging

    yield
    reset_logging()


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        environment="testing",
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        log_level="DEBUG",
    )


@pytest.fixture
def engine(settings):
    pytest.importorskip("sqlalchemy")
    from app.db.session import build_engine

    eng = build_engine(settings.database_url)
    yield eng
    eng.dispose()


@pytest.fixture
def client(settings):
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    pytest.importorskip("sqlalchemy")
    from fastapi.testclient import TestClient

    from app.main import create_app

    with TestClient(create_app(settings)) as test_client:  # 'with' runs startup/shutdown
        yield test_client

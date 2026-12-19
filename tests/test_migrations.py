"""Alembic migration structure. Requires sqlalchemy and alembic."""

from pathlib import Path

from tests._requires import requires_alembic

pytestmark = requires_alembic

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_TABLES = {
    "market_candles",
    "market_ticks",
    "market_events",
    "analysis_runs",
    "agent_reports",
    "trade_candidates",
    "paper_trades",
    "trade_journals",
    "system_events",
}


def _config(url: str):
    from alembic.config import Config

    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    cfg.attributes["database_url"] = url
    return cfg


def test_upgrade_head_creates_all_tables(tmp_path):
    from alembic import command
    from sqlalchemy import create_engine, inspect

    url = f"sqlite:///{tmp_path / 'm.db'}"
    command.upgrade(_config(url), "head")
    eng = create_engine(url)
    try:
        assert EXPECTED_TABLES <= set(inspect(eng).get_table_names())
    finally:
        eng.dispose()


def test_migrated_schema_matches_models(tmp_path):
    from alembic import command
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    from sqlalchemy import create_engine

    import app.models  # noqa: F401
    from app.db.base import Base

    url = f"sqlite:///{tmp_path / 'm.db'}"
    command.upgrade(_config(url), "head")
    eng = create_engine(url)
    try:
        with eng.connect() as connection:
            diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)
        assert diff == []
    finally:
        eng.dispose()


def test_downgrade_base_removes_tables(tmp_path):
    from alembic import command
    from sqlalchemy import create_engine, inspect

    url = f"sqlite:///{tmp_path / 'm.db'}"
    cfg = _config(url)
    command.upgrade(cfg, "head")
    command.downgrade(cfg, "base")
    eng = create_engine(url)
    try:
        assert not (EXPECTED_TABLES & set(inspect(eng).get_table_names()))
    finally:
        eng.dispose()

"""Database connectivity and initialization. Requires sqlalchemy."""

from tests._requires import requires_sqlalchemy

pytestmark = requires_sqlalchemy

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


def test_build_engine_creates_missing_parent_directory(tmp_path):
    from app.db.session import build_engine

    db_path = tmp_path / "a" / "b" / "agtd.db"
    eng = build_engine(f"sqlite:///{db_path}")
    try:
        assert db_path.parent.is_dir()
    finally:
        eng.dispose()


def test_check_connection_true_for_working_database(engine):
    from app.db.session import check_connection

    assert check_connection(engine) is True


def test_check_connection_false_and_does_not_raise_for_unreachable_database(tmp_path):
    from sqlalchemy import create_engine

    from app.db.session import check_connection

    # Parent directory does not exist and is deliberately not created -> SQLite cannot open the file.
    broken = create_engine(f"sqlite:///{tmp_path / 'missing' / 'x.db'}")
    try:
        assert check_connection(broken) is False
    finally:
        broken.dispose()


def test_sqlite_foreign_keys_are_enforced(engine):
    with engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def test_init_db_creates_all_tables(engine):
    from sqlalchemy import inspect

    from app.db.init_db import init_db

    init_db(engine)
    assert EXPECTED_TABLES <= set(inspect(engine).get_table_names())


def test_init_db_is_idempotent(engine):
    from sqlalchemy import inspect

    from app.db.init_db import init_db

    init_db(engine)
    init_db(engine)
    assert EXPECTED_TABLES <= set(inspect(engine).get_table_names())


def test_expected_indexes_exist(engine):
    from sqlalchemy import inspect

    from app.db.init_db import init_db

    init_db(engine)
    inspector = inspect(engine)
    assert "ix_market_ticks_symbol_tick_time" in {i["name"] for i in inspector.get_indexes("market_ticks")}
    assert "ix_analysis_runs_status" in {i["name"] for i in inspector.get_indexes("analysis_runs")}
    assert "ix_system_events_event_type_created_at" in {
        i["name"] for i in inspector.get_indexes("system_events")
    }
    unique_names = {u["name"] for u in inspector.get_unique_constraints("market_candles")}
    assert "uq_market_candles_symbol_timeframe_open_time" in unique_names

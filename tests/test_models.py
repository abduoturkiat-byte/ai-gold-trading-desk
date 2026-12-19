"""Model structure only (identifiers, timestamps, relationships, constraints). No trading logic exists."""

from datetime import datetime, timezone

import pytest

from tests._requires import requires_sqlalchemy

pytestmark = requires_sqlalchemy

T0 = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def session(engine):
    from sqlalchemy.orm import Session

    from app.db.init_db import init_db

    init_db(engine)
    with Session(engine, expire_on_commit=False) as s:
        yield s


def _chain(session):
    from app.models import AnalysisRun, PaperTrade, TradeCandidate

    run = AnalysisRun(symbol="XAUUSD")
    candidate = TradeCandidate(analysis_run=run, symbol="XAUUSD", direction="buy")
    paper = PaperTrade(
        trade_candidate=candidate, symbol="XAUUSD", direction="buy", lot_size=0.01, entry_price=2650.5
    )
    session.add_all([run, candidate, paper])
    session.commit()
    return run, candidate, paper


def test_identifiers_defaults_and_timestamps(session):
    run, candidate, paper = _chain(session)
    assert run.id and candidate.id and paper.id
    assert len({run.public_id, candidate.public_id, paper.public_id}) == 3
    assert run.status == "pending" and run.trigger == "manual"
    assert candidate.status == "proposed"
    assert paper.status == "open"
    for obj in (run, candidate, paper):
        assert obj.created_at.tzinfo is not None
        assert obj.created_at.utcoffset().total_seconds() == 0


def test_timestamps_roundtrip_as_aware_utc(session):
    from sqlalchemy import select

    from app.models import MarketTick

    session.add(MarketTick(symbol="XAUUSD", tick_time=T0, bid=2650.1, ask=2650.3))
    session.commit()
    session.expire_all()
    tick = session.scalars(select(MarketTick)).one()
    assert tick.tick_time == T0
    assert tick.tick_time.tzinfo is not None


def test_naive_datetime_is_rejected(session):
    from sqlalchemy.exc import StatementError

    from app.models import MarketTick

    session.add(MarketTick(symbol="XAUUSD", tick_time=datetime(2026, 1, 5, 10, 0), bid=1, ask=2))
    with pytest.raises(StatementError):
        session.commit()
    session.rollback()


def test_relationships_navigate_both_ways(session):
    from app.models import AgentReport, TradeJournal

    run, candidate, paper = _chain(session)
    session.add(AgentReport(analysis_run=run, agent_name="placeholder-agent"))
    session.add(TradeJournal(paper_trade=paper, content="note"))
    session.commit()
    assert [r.agent_name for r in run.agent_reports] == ["placeholder-agent"]
    assert run.trade_candidates == [candidate]
    assert candidate.paper_trades == [paper]
    assert paper.journal_entries[0].content == "note"
    assert paper.trade_candidate.analysis_run is run


def test_candle_uniqueness(session):
    from sqlalchemy.exc import IntegrityError

    from app.models import MarketCandle

    def candle():
        return MarketCandle(
            symbol="XAUUSD",
            timeframe="M30",
            open_time=T0,
            open_price=1,
            high_price=2,
            low_price=0.5,
            close_price=1.5,
        )

    session.add(candle())
    session.commit()
    session.add(candle())
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_foreign_key_is_enforced(session):
    from sqlalchemy.exc import IntegrityError

    from app.models import TradeCandidate

    session.add(TradeCandidate(analysis_run_id=999_999, symbol="XAUUSD", direction="buy"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_analysis_run_with_candidates_cannot_be_deleted(session):
    from sqlalchemy.exc import IntegrityError

    run, _candidate, _paper = _chain(session)
    session.delete(run)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_deleting_a_paper_trade_removes_its_journal(session):
    from sqlalchemy import func, select

    from app.models import TradeJournal

    _run, _candidate, paper = _chain(session)
    session.add(TradeJournal(paper_trade=paper, content="note"))
    session.commit()
    session.delete(paper)
    session.commit()
    assert session.scalar(select(func.count()).select_from(TradeJournal)) == 0


def test_system_event_and_market_event_store_json(session):
    from sqlalchemy import select

    from app.models import MarketEvent, SystemEvent

    session.add(SystemEvent(level="INFO", event_type="startup", message="ok", details={"k": [1, 2]}))
    session.add(MarketEvent(event_time=T0, title="Placeholder event", details={"a": 1}))
    session.commit()
    session.expire_all()
    assert session.scalars(select(SystemEvent)).one().details == {"k": [1, 2]}
    assert session.scalars(select(MarketEvent)).one().details == {"a": 1}

"""Market data entities: MarketCandle, MarketTick, MarketEvent. Storage only, no logic."""

from datetime import datetime

from sqlalchemy import JSON, Index, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, BigIntId, CreatedAtMixin, Price, TimestampMixin, UTCDateTime, Volume


class MarketCandle(TimestampMixin, Base):
    __tablename__ = "market_candles"
    __table_args__ = (
        UniqueConstraint(
            "symbol", "timeframe", "open_time", name="uq_market_candles_symbol_timeframe_open_time"
        ),
    )

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    timeframe: Mapped[str] = mapped_column(String(8), nullable=False)
    open_time: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    open_price: Mapped[float] = mapped_column(Price, nullable=False)
    high_price: Mapped[float] = mapped_column(Price, nullable=False)
    low_price: Mapped[float] = mapped_column(Price, nullable=False)
    close_price: Mapped[float] = mapped_column(Price, nullable=False)
    volume: Mapped[float] = mapped_column(Volume, nullable=False, default=0, server_default=text("0"))
    spread: Mapped[int | None] = mapped_column(Integer)
    source: Mapped[str | None] = mapped_column(String(32))


class MarketTick(CreatedAtMixin, Base):
    __tablename__ = "market_ticks"
    __table_args__ = (Index("ix_market_ticks_symbol_tick_time", "symbol", "tick_time"),)

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    tick_time: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    bid: Mapped[float] = mapped_column(Price, nullable=False)
    ask: Mapped[float] = mapped_column(Price, nullable=False)
    last_price: Mapped[float | None] = mapped_column(Price)
    volume: Mapped[float | None] = mapped_column(Volume)
    source: Mapped[str | None] = mapped_column(String(32))


class MarketEvent(TimestampMixin, Base):
    __tablename__ = "market_events"
    __table_args__ = (
        Index("ix_market_events_event_time", "event_time"),
        Index("ix_market_events_impact_event_time", "impact", "event_time"),
    )

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    event_time: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(64))
    currency: Mapped[str | None] = mapped_column(String(8))
    impact: Mapped[str | None] = mapped_column(String(16))
    source: Mapped[str | None] = mapped_column(String(64))
    actual: Mapped[str | None] = mapped_column(String(64))
    forecast: Mapped[str | None] = mapped_column(String(64))
    previous: Mapped[str | None] = mapped_column(String(64))
    details: Mapped[dict | None] = mapped_column(JSON)

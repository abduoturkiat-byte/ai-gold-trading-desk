"""Trading entities: TradeCandidate, PaperTrade, TradeJournal.

Storage only. No strategy, signal, order-execution or paper-trading logic exists yet.
Column sets are provisional and must be reviewed in Phase 1.
"""

from datetime import datetime

from sqlalchemy import JSON, Float, ForeignKey, Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, BigIntId, Money, Price, TimestampMixin, UTCDateTime, new_public_id


class TradeCandidate(TimestampMixin, Base):
    __tablename__ = "trade_candidates"
    __table_args__ = (
        Index("ix_trade_candidates_symbol_status", "symbol", "status"),
        Index("ix_trade_candidates_analysis_run_id", "analysis_run_id"),
    )

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    public_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, default=new_public_id)
    analysis_run_id: Mapped[int] = mapped_column(
        BigIntId, ForeignKey("analysis_runs.id", ondelete="RESTRICT"), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    order_type: Mapped[str] = mapped_column(
        String(24), nullable=False, default="market", server_default=text("'market'")
    )
    entry_price: Mapped[float | None] = mapped_column(Price)
    stop_loss: Mapped[float | None] = mapped_column(Price)
    take_profit: Mapped[float | None] = mapped_column(Price)
    confidence: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="proposed", server_default=text("'proposed'")
    )
    rationale: Mapped[str | None] = mapped_column(Text)
    details: Mapped[dict | None] = mapped_column(JSON)
    expires_at: Mapped[datetime | None] = mapped_column(UTCDateTime())

    analysis_run: Mapped["AnalysisRun"] = relationship(back_populates="trade_candidates")
    paper_trades: Mapped[list["PaperTrade"]] = relationship(back_populates="trade_candidate")


class PaperTrade(TimestampMixin, Base):
    __tablename__ = "paper_trades"
    __table_args__ = (
        Index("ix_paper_trades_status", "status"),
        Index("ix_paper_trades_trade_candidate_id", "trade_candidate_id"),
    )

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    public_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, default=new_public_id)
    trade_candidate_id: Mapped[int] = mapped_column(
        BigIntId, ForeignKey("trade_candidates.id", ondelete="RESTRICT"), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    lot_size: Mapped[float] = mapped_column(Money, nullable=False)
    entry_price: Mapped[float] = mapped_column(Price, nullable=False)
    stop_loss: Mapped[float | None] = mapped_column(Price)
    take_profit: Mapped[float | None] = mapped_column(Price)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="open", server_default=text("'open'")
    )
    opened_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    closed_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    exit_price: Mapped[float | None] = mapped_column(Price)
    pnl: Mapped[float | None] = mapped_column(Money)
    close_reason: Mapped[str | None] = mapped_column(String(32))

    trade_candidate: Mapped["TradeCandidate"] = relationship(back_populates="paper_trades")
    journal_entries: Mapped[list["TradeJournal"]] = relationship(
        back_populates="paper_trade", cascade="all, delete-orphan", passive_deletes=True
    )


class TradeJournal(TimestampMixin, Base):
    __tablename__ = "trade_journals"
    __table_args__ = (Index("ix_trade_journals_paper_trade_id", "paper_trade_id"),)

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    paper_trade_id: Mapped[int] = mapped_column(
        BigIntId, ForeignKey("paper_trades.id", ondelete="CASCADE"), nullable=False
    )
    entry_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="note", server_default=text("'note'")
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[list | None] = mapped_column(JSON)

    paper_trade: Mapped["PaperTrade"] = relationship(back_populates="journal_entries")

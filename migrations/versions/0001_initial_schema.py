"""initial schema (Phase 0)

Revision ID: 0001
Revises:
Create Date: 2026-12-19

Hand-written (autogenerate was not available when Phase 0 was built). tests/test_migrations.py
compares the migrated schema with the ORM metadata to catch any drift.
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

BIGINT_ID = sa.BigInteger().with_variant(sa.Integer(), "sqlite")
PRICE = sa.Numeric(18, 5, asdecimal=False)
VOLUME = sa.Numeric(20, 4, asdecimal=False)
MONEY = sa.Numeric(18, 2, asdecimal=False)


def _utc():
    return sa.DateTime(timezone=True)


def _created_at():
    return sa.Column("created_at", _utc(), server_default=sa.func.now(), nullable=False)


def _updated_at():
    return sa.Column("updated_at", _utc(), server_default=sa.func.now(), nullable=False)


def _id(table: str):
    return sa.Column("id", BIGINT_ID, autoincrement=True, nullable=False)


def upgrade() -> None:
    op.create_table(
        "analysis_runs",
        _id("analysis_runs"),
        sa.Column("public_id", sa.String(36), nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("status", sa.String(16), server_default=sa.text("'pending'"), nullable=False),
        sa.Column("trigger", sa.String(32), server_default=sa.text("'manual'"), nullable=False),
        sa.Column("started_at", _utc(), nullable=True),
        sa.Column("completed_at", _utc(), nullable=True),
        sa.Column("parameters", sa.JSON(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_analysis_runs"),
        sa.UniqueConstraint("public_id", name="uq_analysis_runs_public_id"),
    )
    op.create_index("ix_analysis_runs_symbol_created_at", "analysis_runs", ["symbol", "created_at"])
    op.create_index("ix_analysis_runs_status", "analysis_runs", ["status"])

    op.create_table(
        "agent_reports",
        _id("agent_reports"),
        sa.Column("analysis_run_id", BIGINT_ID, nullable=False),
        sa.Column("agent_name", sa.String(64), nullable=False),
        sa.Column("status", sa.String(16), server_default=sa.text("'pending'"), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_agent_reports"),
        sa.ForeignKeyConstraint(
            ["analysis_run_id"],
            ["analysis_runs.id"],
            name="fk_agent_reports_analysis_run_id_analysis_runs",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_agent_reports_analysis_run_id_agent_name", "agent_reports", ["analysis_run_id", "agent_name"]
    )

    op.create_table(
        "trade_candidates",
        _id("trade_candidates"),
        sa.Column("public_id", sa.String(36), nullable=False),
        sa.Column("analysis_run_id", BIGINT_ID, nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("direction", sa.String(8), nullable=False),
        sa.Column("order_type", sa.String(24), server_default=sa.text("'market'"), nullable=False),
        sa.Column("entry_price", PRICE, nullable=True),
        sa.Column("stop_loss", PRICE, nullable=True),
        sa.Column("take_profit", PRICE, nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("status", sa.String(16), server_default=sa.text("'proposed'"), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("expires_at", _utc(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_trade_candidates"),
        sa.UniqueConstraint("public_id", name="uq_trade_candidates_public_id"),
        sa.ForeignKeyConstraint(
            ["analysis_run_id"],
            ["analysis_runs.id"],
            name="fk_trade_candidates_analysis_run_id_analysis_runs",
            ondelete="RESTRICT",
        ),
    )
    op.create_index("ix_trade_candidates_symbol_status", "trade_candidates", ["symbol", "status"])
    op.create_index("ix_trade_candidates_analysis_run_id", "trade_candidates", ["analysis_run_id"])

    op.create_table(
        "paper_trades",
        _id("paper_trades"),
        sa.Column("public_id", sa.String(36), nullable=False),
        sa.Column("trade_candidate_id", BIGINT_ID, nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("direction", sa.String(8), nullable=False),
        sa.Column("lot_size", MONEY, nullable=False),
        sa.Column("entry_price", PRICE, nullable=False),
        sa.Column("stop_loss", PRICE, nullable=True),
        sa.Column("take_profit", PRICE, nullable=True),
        sa.Column("status", sa.String(16), server_default=sa.text("'open'"), nullable=False),
        sa.Column("opened_at", _utc(), nullable=True),
        sa.Column("closed_at", _utc(), nullable=True),
        sa.Column("exit_price", PRICE, nullable=True),
        sa.Column("pnl", MONEY, nullable=True),
        sa.Column("close_reason", sa.String(32), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_paper_trades"),
        sa.UniqueConstraint("public_id", name="uq_paper_trades_public_id"),
        sa.ForeignKeyConstraint(
            ["trade_candidate_id"],
            ["trade_candidates.id"],
            name="fk_paper_trades_trade_candidate_id_trade_candidates",
            ondelete="RESTRICT",
        ),
    )
    op.create_index("ix_paper_trades_status", "paper_trades", ["status"])
    op.create_index("ix_paper_trades_trade_candidate_id", "paper_trades", ["trade_candidate_id"])

    op.create_table(
        "trade_journals",
        _id("trade_journals"),
        sa.Column("paper_trade_id", BIGINT_ID, nullable=False),
        sa.Column("entry_type", sa.String(32), server_default=sa.text("'note'"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_trade_journals"),
        sa.ForeignKeyConstraint(
            ["paper_trade_id"],
            ["paper_trades.id"],
            name="fk_trade_journals_paper_trade_id_paper_trades",
            ondelete="CASCADE",
        ),
    )
    op.create_index("ix_trade_journals_paper_trade_id", "trade_journals", ["paper_trade_id"])

    op.create_table(
        "market_candles",
        _id("market_candles"),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("timeframe", sa.String(8), nullable=False),
        sa.Column("open_time", _utc(), nullable=False),
        sa.Column("open_price", PRICE, nullable=False),
        sa.Column("high_price", PRICE, nullable=False),
        sa.Column("low_price", PRICE, nullable=False),
        sa.Column("close_price", PRICE, nullable=False),
        sa.Column("volume", VOLUME, server_default=sa.text("0"), nullable=False),
        sa.Column("spread", sa.Integer(), nullable=True),
        sa.Column("source", sa.String(32), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_market_candles"),
        sa.UniqueConstraint(
            "symbol", "timeframe", "open_time", name="uq_market_candles_symbol_timeframe_open_time"
        ),
    )

    op.create_table(
        "market_ticks",
        _id("market_ticks"),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("tick_time", _utc(), nullable=False),
        sa.Column("bid", PRICE, nullable=False),
        sa.Column("ask", PRICE, nullable=False),
        sa.Column("last_price", PRICE, nullable=True),
        sa.Column("volume", VOLUME, nullable=True),
        sa.Column("source", sa.String(32), nullable=True),
        _created_at(),
        sa.PrimaryKeyConstraint("id", name="pk_market_ticks"),
    )
    op.create_index("ix_market_ticks_symbol_tick_time", "market_ticks", ["symbol", "tick_time"])

    op.create_table(
        "market_events",
        _id("market_events"),
        sa.Column("event_time", _utc(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("category", sa.String(64), nullable=True),
        sa.Column("currency", sa.String(8), nullable=True),
        sa.Column("impact", sa.String(16), nullable=True),
        sa.Column("source", sa.String(64), nullable=True),
        sa.Column("actual", sa.String(64), nullable=True),
        sa.Column("forecast", sa.String(64), nullable=True),
        sa.Column("previous", sa.String(64), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        _created_at(),
        _updated_at(),
        sa.PrimaryKeyConstraint("id", name="pk_market_events"),
    )
    op.create_index("ix_market_events_event_time", "market_events", ["event_time"])
    op.create_index("ix_market_events_impact_event_time", "market_events", ["impact", "event_time"])

    op.create_table(
        "system_events",
        _id("system_events"),
        sa.Column("level", sa.String(16), nullable=False),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("component", sa.String(64), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        _created_at(),
        sa.PrimaryKeyConstraint("id", name="pk_system_events"),
    )
    op.create_index("ix_system_events_event_type_created_at", "system_events", ["event_type", "created_at"])
    op.create_index("ix_system_events_level_created_at", "system_events", ["level", "created_at"])


def downgrade() -> None:
    # Reverse dependency order: children before parents.
    op.drop_table("system_events")
    op.drop_table("market_events")
    op.drop_table("market_ticks")
    op.drop_table("market_candles")
    op.drop_table("trade_journals")
    op.drop_table("paper_trades")
    op.drop_table("trade_candidates")
    op.drop_table("agent_reports")
    op.drop_table("analysis_runs")

"""System entity: SystemEvent (operational audit/event log stored in the database)."""

from sqlalchemy import JSON, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, BigIntId, CreatedAtMixin


class SystemEvent(CreatedAtMixin, Base):
    __tablename__ = "system_events"
    __table_args__ = (
        Index("ix_system_events_event_type_created_at", "event_type", "created_at"),
        Index("ix_system_events_level_created_at", "level", "created_at"),
    )

    id: Mapped[int] = mapped_column(BigIntId, primary_key=True, autoincrement=True)
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    component: Mapped[str | None] = mapped_column(String(64))
    details: Mapped[dict | None] = mapped_column(JSON)

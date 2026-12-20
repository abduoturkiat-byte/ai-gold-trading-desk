"""Database initialization.

``init_db`` creates any missing tables directly from the models. It is a development
convenience (SQLite). Schema evolution and PostgreSQL use Alembic (see migrations/).
Do not mix both on the same database: set AGTD_DB_AUTO_CREATE=false when using Alembic.
"""

from sqlalchemy.engine import Engine

from app import models  # noqa: F401  (importing registers every model on Base.metadata)
from app.db.base import Base
from app.logging_config import get_logger

logger = get_logger("db")


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(engine)
    logger.info("Database initialized (%d tables)", len(Base.metadata.tables))

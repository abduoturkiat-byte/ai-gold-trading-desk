"""Skip markers for tests whose third-party packages are missing.

A skip is NOT a pass. tests/test_dependencies.py FAILS when required packages are missing,
so an incomplete environment can never look green.
"""

import importlib.util

import pytest


def _missing(*names: str) -> list[str]:
    return [name for name in names if importlib.util.find_spec(name) is None]


requires_sqlalchemy = pytest.mark.skipif(
    bool(_missing("sqlalchemy")), reason="sqlalchemy is not installed"
)
requires_alembic = pytest.mark.skipif(
    bool(_missing("sqlalchemy", "alembic")), reason="sqlalchemy/alembic not installed"
)
requires_api = pytest.mark.skipif(
    bool(_missing("fastapi", "httpx", "sqlalchemy")), reason="fastapi/httpx/sqlalchemy not installed"
)

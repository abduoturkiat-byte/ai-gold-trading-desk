"""Environment check. FAILS (does not skip) when required packages are missing."""

import importlib.util
import sys

REQUIRED_MODULES = ("fastapi", "uvicorn", "sqlalchemy", "alembic", "pydantic", "dotenv", "httpx")


def test_python_version_is_supported():
    assert sys.version_info >= (3, 11)


def test_required_packages_are_installed():
    missing = [name for name in REQUIRED_MODULES if importlib.util.find_spec(name) is None]
    assert not missing, f"Missing packages: {missing}. Run: pip install -r requirements-dev.txt"

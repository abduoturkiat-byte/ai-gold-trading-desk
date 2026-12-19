# CURRENT_STATE.md

Last updated: 2026-12-19 (end of Phase 0 build)

## Current phase

**Phase 0 — Foundation & Project Initialization.** Implementation written; **verification is
only partial** (see Tests executed and Known issues). Not yet approved as complete.

## Completed tasks

- Project structure with separated API, configuration, database, models, logging and tests.
- FastAPI application factory (`app.main:create_app`), startup/shutdown lifespan.
- Environment-variable configuration (`AGTD_*`, optional `.env`), validation, secret-safe errors.
- SQLAlchemy 2.0 database layer, SQLite for development, PostgreSQL-compatible design.
- Nine entities modeled (storage only): MarketCandle, MarketTick, MarketEvent, AnalysisRun,
  AgentReport, TradeCandidate, PaperTrade, TradeJournal, SystemEvent — with indexes, UTC
  timestamps, integer ids, public UUIDs on AnalysisRun/TradeCandidate/PaperTrade, foreign keys.
- Alembic structure and hand-written initial migration `0001`.
- `GET /health` and `GET /api/v1/system/info`.
- Logging (stdout, optional rotating file, text or JSON).
- Test suite (54 tests), PROJECT_RULES.md, README.md, this file.

## Pending tasks

- Install `requirements-dev.txt` and run the full test suite (the build sandbox could not).
- Confirm the dependency pins resolve on PyPI.
- Owner review of Phase 0, then explicit approval for Phase 1.

## Files created

Root: `README.md`, `PROJECT_RULES.md`, `CURRENT_STATE.md`, `requirements.txt`,
`requirements-dev.txt`, `.env.example`, `.gitignore`, `pytest.ini`, `alembic.ini`.

`app/`: `__init__.py`, `main.py`, `config.py`, `logging_config.py`, `meta.py`,
`api/{__init__,deps,health,schemas}.py`, `api/v1/{__init__,system}.py`,
`db/{__init__,base,session,init_db}.py`,
`models/{__init__,market,analysis,trading,system}.py`.

`migrations/`: `env.py`, `script.py.mako`, `versions/0001_initial_schema.py`.

`tests/`: `__init__.py`, `_requires.py`, `conftest.py`, `test_dependencies.py`,
`test_config.py`, `test_logging.py`, `test_database.py`, `test_models.py`,
`test_migrations.py`, `test_health.py`, `test_system_info.py`, `test_startup.py`.

## Tests executed

Environment: Python 3.13.18, pytest 9.1.1, pydantic 2.13.5, python-dotenv 1.2.3.
**Not installed in the sandbox and not installable (network off): fastapi, sqlalchemy, alembic, httpx.**

Command: `python3 -m pytest` — actual result: **22 passed, 1 failed, 31 skipped**.

- PASSED (22): `test_config.py` (config defaults, env/.env loading and precedence, invalid
  and missing values, secret-safe errors, immutability) and `test_logging.py` (stdout, levels,
  JSON, exceptions, file logging, idempotency, reset), plus the Python-version check.
- FAILED (1): `test_dependencies.py::test_required_packages_are_installed` — correctly reports
  missing `fastapi, sqlalchemy, alembic, httpx`. This is an environment gap, not a code result.
- SKIPPED (31), **NOT run, so no result exists**: all of `test_database.py`, `test_models.py`,
  `test_migrations.py`, `test_health.py`, `test_system_info.py`, `test_startup.py`.

Also executed: `python3 -m compileall app migrations tests` (all files compile), and a scripted
static comparison of the migration against the models (table, index, unique-constraint and
column names match). Static checks do not replace running the tests.

## Known issues

1. **The application has never been started and the API, database, model and migration tests
   have never run.** Acceptance criteria "application starts", "health endpoint responds" and
   "database initializes" are therefore **unverified**.
2. Dependency pins for fastapi, uvicorn, SQLAlchemy, alembic, pydantic, python-dotenv, pytest
   and httpx are from knowledge, unchecked against PyPI. Config/logging tests ran on pydantic
   2.13.5 / dotenv 1.2.3, not the pinned 2.10.4 / 1.0.1.
3. Migration `0001` is hand-written; `test_migrated_schema_matches_models` is meant to catch drift
   but has not run. It compares structure only (no type or server-default comparison).
4. Model columns are provisional (storage only) and need review in Phase 1.
5. No authentication: `/health` and `/api/v1/system/info` are public (they expose no secrets).
6. `AGTD_DB_AUTO_CREATE` defaults to `true` in every environment, including production.
7. Tested nowhere on PostgreSQL; no PostgreSQL driver is installed (intentional in Phase 0).
8. Python 3.11/3.12 unverified.

## Next approved task

None. **Do not start Phase 1.** Required first: run the full suite in a complete environment,
fix anything it finds, then the owner reviews Phase 0 and gives explicit approval.

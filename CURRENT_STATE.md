# CURRENT_STATE.md

Last updated: 2026-12-19 (after first full test run)

## Current phase

**Phase 0 — Foundation & Project Initialization.** Implemented and the automated suite passes.
Awaiting owner review. Not yet approved as complete.

## Completed tasks

- Project structure with separated API, configuration, database, models, logging and tests.
- FastAPI application factory (`app.main:create_app`), startup/shutdown lifespan.
- Environment-variable configuration (`AGTD_*`, optional `.env`), validation, secret-safe errors.
- SQLAlchemy database layer, SQLite for development, PostgreSQL-compatible design.
- Nine entities modeled (storage only): MarketCandle, MarketTick, MarketEvent, AnalysisRun,
  AgentReport, TradeCandidate, PaperTrade, TradeJournal, SystemEvent — with indexes, UTC
  timestamps, integer ids, public UUIDs on AnalysisRun/TradeCandidate/PaperTrade, foreign keys.
- Alembic structure and hand-written initial migration `0001` (checked against the models by a test).
- `GET /health` and `GET /api/v1/system/info`.
- Logging (stdout, optional rotating file, text or JSON).
- Test suite (54 tests), PROJECT_RULES.md, README.md, this file.
- Dependency pins replaced with the versions actually installed and tested (see below).
- Phase 0 merged into `main` (PR #1, 2026-12-21).
- **Status page (added 2026-12-21 on branch `status-page`, owner-approved, not yet merged):** read-only Arabic page
  at `/` (`app/web/*`, `app/api/ui.py`), `status_page` added to `ENABLED_MODULES`, 5 new tests in `tests/test_ui.py`,
  rules and README updated. Checked so far: JavaScript syntax (`node --check`), element ids, balanced HTML, no external
  URLs, and a headless-Chrome render with **mocked** API data (no console errors). **Not yet run against the real
  server, and the new/changed tests have not been executed** (the build sandbox has no fastapi).

## Pending tasks

- Run `python -m pytest` on the `status-page` branch (expected 59 passed) and open `/` in the Codespace browser.
- Look at the remaining pytest warnings (only one of the 5 has been seen).
- Re-run `pip install -r requirements-dev.txt` in a fresh virtualenv to confirm the pins resolve.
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

1. Build sandbox (Python 3.13.18; fastapi, sqlalchemy, alembic, httpx not installable):
   22 passed, 1 failed (missing packages), 31 skipped. Only config/logging tests really ran.
2. GitHub Codespaces, Python 3.14.2, latest packages installed without pins:
   **53 passed, 1 failed, 5 warnings.** The failure was `test_app_starts_and_exposes_expected_routes`
   (`'_IncludedRouter' object has no attribute 'path'`): a test portability bug, not an application bug.
3. Same Codespace after the test fix (`git pull`, `python -m pytest`):
   **54 passed, 5 warnings in 2.10s.** This covers startup, health, system info, database
   connectivity and initialization, models, migrations (upgrade, schema vs models, downgrade),
   configuration (missing/invalid values) and logging.

Versions in that run: alembic 1.20.1, fastapi 0.168.3, httpx 0.29.0, pydantic 2.14.4,
pytest 9.2.0, python-dotenv 1.2.4, SQLAlchemy 2.1.10, starlette 1.11.2, uvicorn 0.58.0.

4. Same Codespace, real server: `uvicorn app.main:create_app --factory --port 8001`, then `curl`:
   - `GET /health` returned `{"status":"ok","version":"0.1.0","database":"connected","timestamp":"2026-12-19T18:02:55.312469Z","environment":"development"}`
   - `GET /api/v1/system/info` returned project name "AI Gold Trading Desk", phase "Phase 0 - Foundation",
     architecture "V1.0", modules `["api","config","database","logging"]`, database type "sqlite".
   Both responses were read from a screenshot of the terminal. No secrets appeared in them.

Not executed: nothing was run on PostgreSQL.

## Known issues

1. Five pytest warnings exist. The one inspected is a `StarletteDeprecationWarning`: using `httpx` with
   `starlette.testclient` is deprecated and the library suggests `httpx2`. It affects test tooling only, not the
   application. Switching would add or change a dependency, so it needs owner approval. The other four were not inspected.
2. Verified on Python 3.14.2 only. Pins have not been re-installed from `requirements.txt` in a fresh environment.
3. Model columns are provisional (storage only) and need review in Phase 1.
4. No authentication: `/health` and `/api/v1/system/info` are public (they expose no secrets).
5. `AGTD_DB_AUTO_CREATE` defaults to `true` in every environment, including production.
6. Not tested on PostgreSQL; no PostgreSQL driver is installed (intentional in Phase 0).

## Next approved task

None. **Do not start Phase 1** until the owner reviews Phase 0 and gives explicit approval.

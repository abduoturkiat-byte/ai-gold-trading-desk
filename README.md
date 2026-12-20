# AI Gold Trading Desk

Backend foundation for an AI-assisted gold (XAUUSD) trading desk.
**Current phase: Phase 0 — Foundation.** No AI agents, strategies or order execution exist yet.

## Purpose

Phase 0 provides the base the later phases build on: a FastAPI service, environment-based
configuration, a PostgreSQL-compatible database layer (SQLite for development), logging,
two status endpoints and an automated test suite. See `PROJECT_RULES.md` for the binding rules.

## Architecture

```
app/
  main.py            application factory + startup/shutdown (lifespan)
  config.py          environment-variable settings (AGTD_ prefix), validation
  logging_config.py  stdout + optional rotating-file logging, text or JSON
  meta.py            project name, version, phase, enabled modules
  api/               HTTP layer: health.py, v1/system.py, ui.py, schemas.py, deps.py
  web/               read-only status page: index.html, style.css, app.js (no dependencies)
  db/                base.py (types, mixins), session.py (engine), init_db.py
  models/            MarketCandle, MarketTick, MarketEvent, AnalysisRun, AgentReport,
                     TradeCandidate, PaperTrade, TradeJournal, SystemEvent (storage only)
migrations/          Alembic environment + 0001_initial_schema.py
tests/               pytest suite
```

Endpoints:

| Method | Path | Returns |
|---|---|---|
| GET | `/health` | status, version, database status, server timestamp (UTC), environment. HTTP 503 if the database is unreachable. |
| GET | `/api/v1/system/info` | project name, current phase, architecture version, enabled modules, database type |

Neither endpoint returns secrets or raw configuration.

Status page: `GET /` shows an Arabic, mobile-friendly, read-only page with the system status.
It only reads the two endpoints above and refreshes every 15 seconds. It has no trading or AI features.

## Python version

Target: **Python 3.14**. The test suite was run on Python 3.14.2 only; other versions are unverified.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt     # runtime + test dependencies, exact pins
cp .env.example .env
```

All steps run on Linux in a terminal, so they work in any browser-based development
environment (for example GitHub Codespaces opened from a phone browser). No desktop-only
tool is required.

## Environment configuration

Variables use the `AGTD_` prefix. Real environment variables override `.env`; empty values
count as unset.

| Variable | Default | Values / notes |
|---|---|---|
| `AGTD_ENVIRONMENT` | `development` | `development`, `testing`, `production` (docs are disabled in production) |
| `AGTD_DATABASE_URL` | `sqlite:///./data/agtd.db` | `sqlite`, `postgresql`, `postgresql+psycopg`, `postgresql+psycopg2` URLs |
| `AGTD_DB_AUTO_CREATE` | `true` | create missing tables at startup; set `false` when using Alembic |
| `AGTD_LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `AGTD_LOG_FORMAT` | `text` | `text` or `json` |
| `AGTD_LOG_FILE` | empty | optional rotating log file path |

Invalid values stop the application at startup with a message naming the variable (never the value).

PostgreSQL: install a driver yourself (for example `psycopg[binary]`; not part of Phase 0),
set `AGTD_DATABASE_URL` and `AGTD_DB_AUTO_CREATE=false`, then run `alembic upgrade head`.

## Running the backend

```bash
uvicorn app.main:create_app --factory --reload
```

Then open `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/api/v1/system/info`
(interactive docs at `/docs` outside production).

## Database migrations

```bash
alembic upgrade head      # apply
alembic downgrade base    # revert everything
```

## Running tests

```bash
python -m pytest
```

In a complete installation nothing is skipped and everything passes. Skipped tests mean
packages are missing; `tests/test_dependencies.py` fails and lists them.

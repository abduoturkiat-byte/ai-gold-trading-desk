# PROJECT_RULES.md — AI Gold Trading Desk

These rules are binding for every contributor (human or AI) and every phase. If a rule seems to
block the work, stop and ask. Do not work around it.

## 1. Authority and scope

1. The approved **V1.0 Technical Specification** is the source of truth for architecture.
2. **No unauthorized scope expansion.** Do not add features, modules, endpoints, tables, columns,
   dependencies or services that the approved phase prompt does not ask for.
3. **No architecture redesign** without explicit written approval from the project owner.
4. **One phase at a time.** After finishing a phase, stop and present the completion report.
   Do not start the next phase until the owner gives explicit approval.
5. If a requirement cannot be completed, say so and explain why. Never silently substitute
   another implementation.

## 2. Phase gates (what is forbidden until its phase is approved)

- AI agents: not implemented.
- Trading strategies and signal logic: not implemented.
- Live order execution: not implemented.
- Paper order execution: not implemented. (The `PaperTrade` table exists as storage only.)
- Market data connectors (MT5 or any broker/data feed): not implemented.
- Authentication/authorization, background workers, schedulers: not implemented.
- Front-end: the only approved UI is the **read-only status page** at `/` (owner approval,
  2026-12-21). It is static, shows only what `/health` and `/api/v1/system/info` already expose,
  uses no third-party scripts, fonts or CDNs, and has no controls that change anything. Any other
  UI (trading screens, charts, forms, login) needs new approval.

`ENABLED_MODULES` in `app/meta.py` must list only modules that exist and are approved.

## 3. Architecture constraints (V1.0)

- Backend: Python + FastAPI.
- Database: SQLite for initial development; the code must stay **PostgreSQL-compatible**
  (SQLAlchemy 2.0 + Alembic, no SQLite-only features, deterministic constraint names).
- Layers stay separated: `app/api`, `app/config.py`, `app/db`, `app/models`,
  `app/logging_config.py`, `tests/`. API code never builds SQL; models contain no business logic.
- Configuration comes only from environment variables (`AGTD_` prefix) and an optional `.env`.
- All timestamps are timezone-aware **UTC**. Naive datetimes are rejected by `UTCDateTime`.
- Schema changes go through an Alembic migration. `init_db` (create_all) is a SQLite
  development convenience only; never mix it with Alembic on the same database.
- Dependencies are pinned exactly. Adding a dependency requires a stated reason and approval.

## 4. Security rules

- Never commit secrets. `.env` is git-ignored; `.env.example` holds placeholders only.
- Never log or return secrets: database URLs, passwords, tokens, API keys.
- `/health` and `/api/v1/system/info` expose only the fields defined in `app/api/schemas.py`.
  Adding a field to these responses is a reviewed change.
- Configuration errors must not echo the offending values.
- Interactive API docs are disabled when `AGTD_ENVIRONMENT=production`.

## 5. Quality rules

- Never fabricate test results. Report only what was actually executed, including failures and
  skipped tests. A skipped test is not a passed test.
- Every behavior change needs a test. Tests must be deterministic and use temporary databases.
- Prefer simple, maintainable solutions over clever ones.
- Keep development possible from a browser-based, mobile-friendly workflow. Explain any step
  that needs a desktop-only environment before attempting it.

## 6. Documentation rules

- `CURRENT_STATE.md` is updated at the end of every phase (and after any significant change):
  phase, completed/pending tasks, files, tests executed, known issues, next approved task.
- `README.md` stays accurate for installation, configuration, running and testing.
- This file may only be changed with the owner's approval.

> Build correctly, test thoroughly, and expand only after validation.

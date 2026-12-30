<!--
====================================================================
 03 — STACK  ·  Level 1 (Constitution)
--------------------------------------------------------------------
 The only CONSTITUTIONAL thing here is the language: Python. Everything else
 (data engine, database, ORM, UI…) is the template's recommended
 DEFAULT STACK: a solid starting point, but
 ADJUSTABLE to the needs of the project. Changing a default is
 documented with an ADR (docs/decisions/); changing the language would
 no longer be a ClearNote_Dev project.
====================================================================
-->

# 03 — Stack

## The invariant

**Python-first.** Python is the floor and the first option of this template — a single language from front to
back reduces friction and context. Everything that follows is *default*, not *law*.

**Other languages are NOT ruled out**, but they live at the **edges** and with a justification (ADR): e.g. a
web front end in TypeScript, SQL, or a binary in Rust/Go. The core is still Python; the polyglot edge is
decided in the **startup conversation** (below) and recorded. **Hypermodularity** (principle 8) is what
makes that edge cheap: adding/changing a language in one zone must not drag the rest along.

## Default stack (recommended — adjustable per project)

This is what the template brings ready to work. It is good as is for most cases; if a
project needs something else, change it and record the reason in an ADR.

| Layer | Default | Why it is the default |
|---|---|---|
| Package manager | **`uv`** | Fast, reproducible `uv.lock`; replaces pip/venv/pip-tools. |
| DataFrames | **Polars** | Fast and memory-efficient; expressive, immutable API. |
| Data interop | **PyArrow**, `fastexcel`, `xlsxwriter` | Parquet/Arrow and Excel without dragging in pandas. |
| Database | **PostgreSQL 18** | Mature OLTP+OLAP; RLS, partitions, extensions, bitemporality. |
| ORM / models | **SQLModel** on **SQLAlchemy 2** | Pydantic typing + the power of SQLAlchemy; a single definition. |
| Driver | **psycopg2** | Stable synchronous driver for Postgres. |
| Migrations | **Alembic** | Versioned schema history; `--autogenerate` from `SQLModel.metadata`. |
| Environment | **Docker + Dev Containers** | Reproducibility (principle 3); "reopen in container" and you are ready. |

> A project can be **Python only** (scripts, analysis, library) and not use a DB, an ORM or Docker.
> Those layers are activated when the project needs them, not because they come in the template.

## Optional menu (activate only when the project asks for it)

Activate them by uncommenting in `requirements.txt` / `docker-compose.yml`. **Never** activate ones that compete with each other.

| Need | Option(s) | Rule |
|---|---|---|
| Standalone API | **FastAPI** + Uvicorn | Only if there is a separate front end or third parties consume the API. |
| Interface | Any **UI framework in Python**: Reflex/NiceGUI (web), Flet (desktop/mobile), PyQt/PySide, ttkbootstrap/Tkinter (desktop), Textual (TUI)… | **Choose ONE** according to the type of app (decided at startup); never two at once. |
| GraphQL API | Strawberry | Instead of, or alongside, REST — with judgment. |
| Analytics / ML | scikit-learn, xgboost, statsmodels, **MLflow** | According to complexity; artifacts go to `data/storage/mlmodels/`. |
| Orchestration | **Prefect** | For pipelines with retries/monitoring. |
| Time series | **TimescaleDB** | Another image inside the `db` service (steps in compose); only if there are time series. |
| Reverse proxy | **Nginx** | Config in `infra/nginx/`; review TLS before production. |
| pandas (legacy) | pandas, numpy, xlrd | **Compatibility only**; never as the main engine next to Polars. |

## Stack startup questions (session 1 conversation)

In the **first session** of a project the stack is settled —in conversation, not by silent default—.
Python-first is the starting point; each answer is **recorded here**. Questions:

1. **Type of interface** → defines the UI framework: web, desktop, mobile, TUI, API without UI, or notebook/script?
2. **Python only, or will there be other languages at some edge?** (web front end in TS, SQL, binary in Rust/Go). If so: in which zone and why?
3. **Data:** is there a database? Postgres (default) or another? ORM (SQLModel by default)? Time series?
4. **Analytics / ML:** does the project need it (`src/analytics/`)? Which libraries?
5. **Integrations / API:** does it expose an API (FastAPI / GraphQL)? Does it consume third parties?
6. **Execution / deployment:** is local dev with Docker enough, or is there orchestration (Prefect) / reverse proxy / deploy?

> The agent in session **triggers** this conversation at startup (State 0) and **does not assume**: it asks and, once
> decided, updates this file. The ritual is in [`new-project.md`](../../docs/contract/new-project.md).
>
> *(Optional, depending on the harness: to run this questioning well you can lean on a requirements
> elicitation skill — e.g. `grill-me` in Helix. It is a mechanism of the harness, not a dependency
> of the template: the questions above are the agnostic source.)*

## Rules that stay (while the default stack is in use)

These do not depend on taste but on the principles (01); they apply as soon as the corresponding layer is in play:

- **Secrets by file** (`*_FILE`), never in plain text in the repo. _(Always applies: it is security, principle 4.)_
- **`uv.lock` is versioned**; after touching dependencies: `uv lock && uv sync`. _(Applies whenever there is Python with uv.)_
- **One** DataFrame engine as standard and **one** UI framework active at a time. _(If they are used.)_
- The DB schema changes **only via Alembic**; governance is applied with the idempotent SQL in
  `src/database/admin/` (see `docs/architecture/db-governance.md`). _(If the project uses Postgres.)_
- If the project adds **Node.js/TypeScript**, the package manager is **pnpm**, with install scripts blocked and
  packages at least 24 hours old (`.npmrc`: `ignore-scripts=true`, `minimum-release-age=1440`).

---

> The stack serves the purpose (00) within the scope (02) and under the principles (01).
> Python is the floor; the rest is scaffolding that is adapted —and justified— project by project.

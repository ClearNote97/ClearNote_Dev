#!/usr/bin/env bash
# =============================================================================
# init.sh — Leaves the development environment READY (idempotent). AUTODETECTS the mode:
# =============================================================================
#   • HOST (Docker CLI present): build + up + (if there is a DB) governance + deps + (if there is a DB) migrations.
#   • INSIDE THE DEVCONTAINER (no Docker CLI): deps + (if there is a DB) governance + migrations.
# The mode is autodetected. In dev, the devcontainer `postCreateCommand` triggers it.
# The DB is OPTIONAL: if none is reachable (COMPOSE_PROFILES without 'db', or a project
# without a database), governance and migrations are SKIPPED automatically — without touching anything.
#
# ENVIRONMENT: development only. APP_ENV decides it (dev by default; 'prod'/'production'
#   aborts). In prod, governance is applied with:
#     APP_ENV=prod ./src/database/admin/run-admin.sh
#
# SEEDS: data seeds (which depend on Alembic tables) go AFTER the migrations
#   (see the commented block). Seeds for earlier DDL go through the Postgres entrypoint.
#
# State 0 → N: in a new project, the deps step GENERATES pyproject.toml + uv.lock
#   (commit them). To leave the template pristine after a test:
#     docker compose down -v && git clean -fx pyproject.toml uv.lock
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")"

COMPOSE="docker compose"

# --- Environment guard: development only --------------------------------------
# APP_ENV from the shell or from .env; "dev" by default. 'prod'/'production' → abort.
APP_ENV="${APP_ENV:-$(grep -E '^APP_ENV=' .env 2>/dev/null | cut -d= -f2- || true)}"
APP_ENV="${APP_ENV:-dev}"
case "${APP_ENV,,}" in
  prod*)
    echo "✋ APP_ENV=$APP_ENV — init.sh is for development only." >&2
    echo "   In prod: deploy with your orchestrator and apply governance with:" >&2
    echo "     APP_ENV=prod ./src/database/admin/run-admin.sh" >&2
    exit 1
    ;;
esac

# --- Python deps with uv (State 0/N) — used inside the container --------------
deps_uv() {
  if [ -f pyproject.toml ] && [ -f uv.lock ]; then
    uv sync --locked
  elif [ -f pyproject.toml ]; then
    uv lock && uv sync
  elif [ -f requirements.txt ]; then
    uv init --no-package --no-workspace . && rm -f main.py
    # If the install fails, the new pyproject.toml stays empty and the next run would say "ready".
    uv add -r requirements.txt || { rm -f pyproject.toml uv.lock; return 1; }
  else
    echo "No requirements.txt or pyproject.toml: nothing to install."
  fi
}

# Value of a .env variable, without its comment.
env_value() { grep -E "^$1=" .env 2>/dev/null | cut -d= -f2- | sed 's/#.*//' | tr -d '[:space:]' || true; }

# --- Does this project have an active DB? (autodetection) ----------------------
# It covers: `db` service commented out/removed, profile "db" off
# (COMPOSE_PROFILES without 'db'), or DB not started. With no DB, governance and
# migrations are skipped — the "no-DB mode" does not require editing this script.
uses_db() {
  if [ -f /.dockerenv ] || ! command -v docker >/dev/null 2>&1; then
    # DEVCONTAINER: we probe the DB port (host:port from .env), resolvable through
    # Docker's internal network. No answer → no DB.
    local h p
    h="$(env_value DB_HOST)"; h="${h:-db}"
    p="$(env_value DB_PORT)"; p="${p:-5432}"
    timeout 3 bash -c ">/dev/tcp/$h/$p" 2>/dev/null && return 0
    # On in .env but not answering is NOT "a project without a database": stop and say so.
    case ",$(env_value COMPOSE_PROFILES)," in
      *,db,*)
        echo "✋ The database is on (COMPOSE_PROFILES=db) but $h:$p does not answer." >&2
        echo "   Check the 'db' service and DB_HOST/DB_PORT in .env, and run init.sh again." >&2
        echo "   Project without a database: leave COMPOSE_PROFILES empty." >&2
        exit 1 ;;
    esac
    return 1
  else
    # HOST: is there a running container of the 'db' service?
    [ -n "$($COMPOSE ps -q db 2>/dev/null)" ]
  fi
}

# --- Context autodetection -----------------------------------------------------
# Inside a container /.dockerenv exists; on the host there is a Docker CLI.
if [ -f /.dockerenv ] || ! command -v docker >/dev/null 2>&1; then
  # ===== DEVCONTAINER MODE =====  (no Docker CLI; VS Code already started what is needed)
  echo "▶ [devcontainer] preparing the environment…"
  echo "  • Dependencies (uv)…";          deps_uv
  if uses_db; then
    echo "  • Governance (admin)…";       ./src/database/admin/run-admin.sh
    echo "  • Migrations (alembic)…";     uv run alembic upgrade head
  else
    echo "  • No DB → governance and migrations are skipped (project without a database)."
  fi
  echo "✅ Development environment ready (devcontainer mode)."
  echo
  bash scripts/smoke-test.sh || echo "⚠️  smoke-test has findings (not blocking): check them above."
  exit 0
fi

# ===== HOST MODE =====  (full orchestration)
# Prepare .env + secret + DB names BEFORE starting (idempotent).
bash scripts/bootstrap-env.sh

# Preflight: the DB naming on the first `up` cannot be undone without recreating the
# volume. If DB_NAME/DB_USER are still placeholders, abort with a clear message.
_dbn="$(env_value DB_NAME)"
_dbu="$(env_value DB_USER)"
if [ "$_dbn" = "db_project_name" ] || [ "$_dbu" = "admin_project" ]; then
  echo "✋ DB_NAME/DB_USER are still placeholders ($_dbn / $_dbu)." >&2
  echo "   Postgres names the database on the FIRST 'up' and it cannot be undone without recreating the volume." >&2
  echo "   Set DB_NAME and DB_USER in .env before going on." >&2
  exit 1
fi

echo "▶ 1/4  Building images and starting services (waits for a healthy DB)…"
$COMPOSE up -d --build --wait

if uses_db; then
  echo "▶ 2/4  Applying governance (admin/00..06) to the database…"
  for f in src/database/admin/[0-9][0-9]_*.sql; do
    echo "     • $(basename "$f")"
    # ON_ERROR_STOP=1 → psql exits with an error and `set -e` aborts the bootstrap.
    $COMPOSE exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < "$f"
  done
else
  echo "▶ 2/4  No DB (profile 'db' off) → governance is skipped."
fi

echo "▶ 3/4  Preparing Python dependencies in app-dev (uv)…"
$COMPOSE exec -T app-dev sh -lc '
  if [ -f pyproject.toml ] && [ -f uv.lock ]; then
    uv sync --locked
  elif [ -f pyproject.toml ]; then
    uv lock && uv sync
  elif [ -f requirements.txt ]; then
    uv init --no-package --no-workspace . && rm -f main.py
    uv add -r requirements.txt || { rm -f pyproject.toml uv.lock; exit 1; }
  fi'

if uses_db; then
  echo "▶ 4/4  Applying migrations (alembic upgrade head)…"
  $COMPOSE exec -T app-dev sh -lc 'uv run alembic upgrade head'
else
  echo "▶ 4/4  No DB → migrations are skipped."
fi

# ── (optional) DATA SEEDS, AFTER migrations ──────────────────────────────────
# For data that depends on tables created by Alembic. Before enabling, remove the
# `./data/seeds:/docker-entrypoint-initdb.d` mount from compose (avoids a double run).
# for f in data/seeds/*.sql; do
#   [ -e "$f" ] || continue
#   $COMPOSE exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < "$f"
# done

echo
echo "✅ Development environment ready. Service status:"
$COMPOSE ps

echo
bash scripts/smoke-test.sh || echo "⚠️  smoke-test has findings (not blocking): check them above."

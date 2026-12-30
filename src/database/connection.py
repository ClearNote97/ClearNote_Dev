"""Connection and SECRET resolution — SINGLE SOURCE OF TRUTH.

EVERYTHING pivots on **APP_ENV**: `dev` (default) or `prod`. The only thing that changes
between environments is **where each secret lives**; the rest is derived.

Used by:
  - `session.py`            → the app's engine + sessions.
  - `migrations/env.py`     → Alembic (autogenerate and upgrade).
  - (equivalent bash variant) `admin/run-admin.sh` and `init.sh`.

Rules (identical in Python and in the bash scripts):
  1. Secrets are ALWAYS read from a FILE (never in plain text in the repo).
     Each secret `X` is resolved by convention, derived from APP_ENV:
       dev  → ./secrets/<file>              (repo, gitignored)
       prod → /run/secrets/<name>           (mounted by the orchestrator/vault)
     The env var `<X>_FILE` overrides the path in any environment.
  2. For the DB: if `DATABASE_URL` comes complete and WITHOUT placeholder, it is respected.
  3. The URL is built with `URL.create()` (escapes credentials; no f-strings).
"""

from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import URL, Engine, event

# Project root: connection.py is in src/database/ → go up 2 levels.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Default synchronous driver (psycopg2, see requirements.txt).
_DRIVER = "postgresql+psycopg2"


def _canon_env(value: str | None) -> str:
    """Normalizes APP_ENV: 'prod'/'production' → 'prod'; anything else → 'dev'."""
    return "prod" if (value or "").strip().lower().startswith("prod") else "dev"


# Canonical value of the environment, computed once on import.
APP_ENV: str = _canon_env(os.getenv("APP_ENV"))


def is_prod() -> bool:
    """True if we are in production (according to APP_ENV)."""
    return APP_ENV == "prod"


# --- Generic secrets (reusable for DB, SECRET_KEY, API keys, etc.) -------------
def secret_path(env_file_var: str, *, dev_filename: str, prod_name: str) -> str:
    """Path of a secret, derived from APP_ENV (or the `<X>_FILE` override).

    - `env_file_var`: name of the env var that can force the path (e.g. 'DB_PASSWORD_FILE').
    - `dev_filename` : file inside ./secrets/ in development (e.g. 'db_password.txt').
    - `prod_name`    : name of the secret in /run/secrets/ in production (e.g. 'db_password').
    """
    override = os.getenv(env_file_var)
    if override:
        return override
    if is_prod():
        return f"/run/secrets/{prod_name}"
    return str(PROJECT_ROOT / "secrets" / dev_filename)


def read_secret(
    env_file_var: str,
    *,
    dev_filename: str,
    prod_name: str,
    plain_var: str | None = None,
    required: bool = False,
) -> str | None:
    """Reads a secret's content from its file (or from plain-text `plain_var`, discouraged).

    If it is missing: with `required`, or when `<X>_FILE` names a file that does not exist, it raises an
    error that says which path it looked at. Otherwise it returns `None` (optional secret).
    """
    path = secret_path(env_file_var, dev_filename=dev_filename, prod_name=prod_name)
    if Path(path).is_file():
        return Path(path).read_text(encoding="utf-8").strip()
    plain = os.getenv(plain_var) if plain_var else None
    if plain is None and (required or os.getenv(env_file_var)):
        raise RuntimeError(
            f"Secret not found: {path} (APP_ENV={APP_ENV}). Create the file, or set {env_file_var}."
        )
    return plain


# --- Named accessors for the project's secrets --------------------------------
def db_password() -> str | None:
    """Database password."""
    return read_secret(
        "DB_PASSWORD_FILE",
        dev_filename="db_password.txt",
        prod_name="db_password",
        plain_var="DB_PASSWORD",  # last resort: not recommended
        required=True,
    )


def app_secret_key() -> str | None:
    """Application secret key (session/token signing)."""
    return read_secret(
        "SECRET_KEY_FILE",
        dev_filename="app_secret_key.txt",
        prod_name="app_secret_key",
        required=True,
    )


def ai_api_key() -> str | None:
    """API key of the AI provider (optional; None if not configured)."""
    return read_secret(
        "AI_API_KEY_FILE",
        dev_filename="ai_api_key.txt",
        prod_name="ai_api_key",
    )


# --- Database connection URL --------------------------------------------------
def build_database_url() -> URL | str:
    """Returns the connection URL according to APP_ENV and its matching secret."""
    # 1. Complete, usable URL provided by the environment → it is respected.
    explicit = os.getenv("DATABASE_URL")
    if explicit and "PASSWORD_HERE" not in explicit:
        return explicit

    # 2. Build it from parts + secret.
    missing = [v for v in ("DB_HOST", "DB_NAME", "DB_USER") if not os.getenv(v)]
    if missing:
        raise RuntimeError(
            f"Incomplete DB configuration (missing: {', '.join(missing)}). "
            "Set DATABASE_URL, or DB_HOST/DB_NAME/DB_USER + the password "
            f"secret. APP_ENV={APP_ENV}."
        )

    return URL.create(
        _DRIVER,
        username=os.getenv("DB_USER"),
        password=db_password(),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )


def database_url_string() -> str:
    """Like `build_database_url()` but always a `str` with the password (for Alembic)."""
    url = build_database_url()
    return url.render_as_string(hide_password=False) if isinstance(url, URL) else url


# --- Never work as superuser --------------------------------------------------
def avoid_superuser(engine: Engine, role: str) -> None:
    """If the account is a superuser, each connection of `engine` continues as `role`.

    A superuser skips RLS, and what it creates belongs to it. In development `DB_USER` is one: the app
    continues as `app_user` and the migrations as `app_owner`. With an account of its own (production)
    it changes nothing.
    """

    @event.listens_for(engine, "connect")
    def _set_role(dbapi_connection, _record) -> None:
        with dbapi_connection.cursor() as cursor:
            cursor.execute("SELECT rolsuper FROM pg_roles WHERE rolname = session_user")
            if cursor.fetchone()[0]:
                cursor.execute(f'SET ROLE "{role}"')
        dbapi_connection.commit()  # without this, the first rollback would undo it

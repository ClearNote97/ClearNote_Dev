"""Alembic migration environment.

- The connection URL is resolved by `src/database/connection.py` (SINGLE SOURCE: it pivots
  on `APP_ENV`, reads the secret from the file, dev/prod) — the SAME one the app uses
  in `session.py`. So Alembic and the app never diverge.
- Migrations run as `app_owner`, the **owner** of the tables: that way `app_user` receives its permissions on
  its own. What needs a superuser (an extension) goes between `RESET ROLE` and `SET ROLE app_owner`.
  The Alembic history lives in schema `app`, not in `public`.
- `target_metadata = SQLModel.metadata` so that `--autogenerate` sees the models.
- Boundary: `admin/` is bootstrap (run by `run-admin.sh` / `init.sh`); the **evolution
  of tables** lives here, including the **per-table RLS policies** (born with their table).
"""

from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool
from sqlmodel import SQLModel

# Project root on the path, to import the canonical connection module.
# env.py is in src/database/migrations/ → go up 3 levels to the root.
_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.database.connection import avoid_superuser, build_database_url, database_url_string

# Import your models here so that autogenerate detects them, for example:
# from src.database.app.models import *

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = SQLModel.metadata

# The migration history lives in schema `app` (not in `public`, which we revoke).
VERSION_TABLE_SCHEMA = "app"

# Schemas owned by SQLModel: autogenerate must ONLY manage these.
# The medallion (bronze/silver/gold) and other hand-written DDL are NOT in SQLModel.metadata;
# without this filter, autogenerate sees them as "missing from the metadata" and **proposes DROP**
# of those tables — a real risk of deleting the warehouse. (Lesson from a real project.)
MANAGED_SCHEMAS = {"app"}


def _include_object(obj, name, type_, reflected, compare_to):
    """Limits autogenerate to MANAGED_SCHEMAS. Tables/columns of other schemas
    (medallion, etc.) are ignored → they are never proposed for DROP."""
    if type_ in ("table", "column"):
        schema = getattr(obj, "schema", None)
        if schema is not None and schema not in MANAGED_SCHEMAS:
            return False
    return True


def _include_name(name, type_, _parent_names):
    """Autogenerate does not even look at the schemas of others (app_owner cannot enter them)."""
    return type_ != "schema" or name is None or name in MANAGED_SCHEMAS


def run_migrations_offline() -> None:
    """Generates the SQL without connecting (--sql mode)."""
    context.configure(
        url=database_url_string(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        version_table_schema=VERSION_TABLE_SCHEMA,
        include_schemas=True,
        include_name=_include_name,
        include_object=_include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Applies the migrations by connecting to the database (engine from connection.py)."""
    connectable = create_engine(build_database_url(), poolclass=pool.NullPool)
    avoid_superuser(connectable, "app_owner")
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table_schema=VERSION_TABLE_SCHEMA,
            include_schemas=True,
            include_name=_include_name,
            include_object=_include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

"""Database engine and sessions (SQLModel + SQLAlchemy 2).

Single source of the connection for the application (endpoints/services ask for
sessions here). **Resolving the URL** (APP_ENV, secrets, dev/prod) lives in
`connection.py` — this module only creates the engine and hands out sessions, so that the
app and Alembic (`migrations/env.py`) share exactly the same logic.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlmodel import Session

from .connection import avoid_superuser, build_database_url

# --- Engine: a single connection pool for the whole process -----------------
# `pool_pre_ping` avoids using dead connections (typical after container restarts).
# `echo` is controlled by the environment, to debug SQL without touching the code.
# The URL is resolved by connection.build_database_url() (it pivots on APP_ENV).
engine = create_engine(
    build_database_url(),
    pool_pre_ping=True,
    echo=os.getenv("SQL_ECHO", "").lower() in {"1", "true", "yes"},
)
avoid_superuser(engine, "app_user")  # otherwise RLS would not apply to the app


def get_session() -> Iterator[Session]:
    """FastAPI-style dependency: hands out a session and guarantees it is closed.

    Usage:
        @app.get("/items")
        def list_items(session: Session = Depends(get_session)):
            ...
    """
    with Session(engine) as session:
        yield session


def set_local_role(session: Session, role: str) -> None:
    """Takes on `role` for the REST of the current transaction (reset on commit/rollback).

    Call it as the FIRST statement of the transaction at every write point that must
    run as the **owner of the data** (e.g. `data_owner`) — typical when writing to the
    medallion under governance.

    ⚠️ It uses `SET LOCAL ROLE`, **not** `SET ROLE`. With a connection pool, a normal `SET ROLE`
    stays **stuck** on the physical connection when it returns to the pool → the next operation
    inherits the role by accident. `SET LOCAL` is limited to the transaction and reset when it ends.

    Example:
        with Session(engine) as s:
            set_local_role(s, "data_owner")
            s.exec(...)      # runs as data_owner
            s.commit()       # here the role goes back to app_user
    """
    safe = '"' + role.replace('"', '""') + '"'  # quoted Postgres identifier
    session.execute(text(f"SET LOCAL ROLE {safe}"))


def set_local_tenant(session: Session, tenant_id: str) -> None:
    """Sets the RLS tenant ONLY for the current transaction. The only authorized place.

    The policies read `app.current_tenant` (via `admin.current_tenant()`). Same risk as
    `SET ROLE`: a session-level `SET` (or `set_config(..., false)`) stays stuck on the pool
    connection and the next request inherits the previous tenant. `set_config(..., true)` lasts
    as long as the transaction. No other place in the code may set `app.current_tenant`.

    If nobody sets it, `current_tenant()` is NULL and the policy returns zero rows: fails closed.

    Example:
        with Session(engine) as s:
            set_local_tenant(s, user.tenant_id)
            s.exec(...)      # RLS filters by that tenant
            s.commit()       # here the context disappears
    """
    session.execute(
        text("SELECT set_config('app.current_tenant', :t, true)"), {"t": str(tenant_id)}
    )


def set_local_user(session: Session, user_id: str) -> None:
    """Sets who is acting, for the audit, ONLY for the current transaction.

    `admin.fn_audit()` stores it in `audit_log.app_user_id`. If nobody sets it, the change is
    recorded anyway, but without the person: only the database role is left. `user_id` is a UUID.
    """
    session.execute(text("SELECT set_config('app.current_user_id', :u, true)"), {"u": str(user_id)})

# src/database — Persistence and governance

Everything about the database.

| Folder | Role |
|---|---|
| `admin/` | **Governance**: roles, schemas, grants, RLS, audit, maintenance (idempotent SQL). |
| `app/` | Models (SQLModel) and repositories of the transactional schema `app`. |
| `medallion/` | Layered warehouse: `bronze` → `silver` → `gold` (hand-written DDL, outside Alembic). |
| `migrations/` | **Alembic** environment; generated migrations go to `versions/`. |

> **`connection.py`** is the **single source** for resolving the connection (it pivots on `APP_ENV`, secret from
> a file, dev/prod). `session.py` (engine + `get_session`) and `migrations/env.py` (Alembic) use it, so that
> app and migrations never diverge. The scripts `admin/run-admin.sh` and `init.sh` replicate the same logic in bash.

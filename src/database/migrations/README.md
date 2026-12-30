# src/database/migrations — Alembic environment

Migration configuration. `env.py` resolves the connection through **`../connection.py`** (the SAME one the app uses;
it pivots on `APP_ENV` and the secret file), uses `SQLModel.metadata` and `version_table_schema='app'`.
**Generated** migrations live in `versions/`.
Generate: `alembic revision --autogenerate -m "..."`; apply: `alembic upgrade head` (inside the container).

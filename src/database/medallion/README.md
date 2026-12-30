# src/database/medallion — Warehouse (medallion architecture)

The project's data warehouse, in layers **bronze → silver → gold**. It is **hand-written DDL**
(not SQLModel models), so **Alembic autogenerate IGNORES it** (the `include_object` filter
in `migrations/env.py`) — it never proposes a DROP of these tables.

> It is called `medallion`, **not** `analytics`, on purpose: *analytics* is analysis/ML and lives in
> `src/analytics/`. This is the **warehouse**, a different thing.

## The layers
- **`bronze/`** — raw landing, faithful to the source; loaders (file→bronze) in `bronze/ingest/`.
- **`silver/`** — cleaning and standardization into canonical concepts; inter-layer SPs in `silver/procedures/`.
- **`gold/`** — analytical consumption: `queries/` (OLAP) and `datasets/` (`gold` views/datasets).

## Boundary database ↔ backend
Here **data is defined and transformed** (DDL, SPs, loaders). The **behaviour** of the app
(services, use cases, auth, orchestration) goes in `src/backend/`.
Rule: *data in Postgres → `database`; behaviour → `backend`.*

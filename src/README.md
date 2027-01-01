# src/ — Implementation (clean architecture)

The code. Separated by responsibility; dependencies point towards the domain, not the other way round.

| Folder | Role |
|---|---|
| `backend/` | API, services, use cases, schemas (application logic). |
| `frontend/` | User interface (views, components, state, services). |
| `database/` | Models, repositories, migrations and **governance** (`admin/`). |
| `analytics/` | Analytics code: ML, statistics, experiment tracking. |
| `utils/` | Cross-cutting utilities (cleaning, formatting) — **Polars-first**. |
| `modules/` | **Optional.** Business areas, when there are two or more that change separately: [when and how](./modules/README.md). |

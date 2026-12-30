# src/database/app — Transactional schema `app` (OLTP)

The application's data models and how they are accessed.

- `models/` — **SQLModel** models (tables of schema `app`). Bitemporality, PII and RLS are decided here, per table.
- `repositories/` — data access: queries and persistence per aggregate.

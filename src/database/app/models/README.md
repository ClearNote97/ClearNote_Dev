# src/database/app/models — SQLModel models (schema `app`)

One class per table. When you create a state/reference table, decide: **bitemporal?**, **PII?**
(omit/mask/hash treatment), **tenant-scoped?** (RLS). Document it in the data dictionary.
Schema changes are made with **Alembic migrations**, not by hand.

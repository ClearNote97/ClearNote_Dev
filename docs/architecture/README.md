# docs/architecture — System design and governance

The *how and why* of the architecture. Key documents:

- **`db-governance.md`** — full data governance design: roles (least privilege),
  schemas (medallion), extensions, grants, RLS, the audit trio, maintenance.
- **`multi-tenancy.md`** — hierarchical multi-tenancy (tenant tree, subtree policy, `ltree`).

> Read them **before** you touch the database. The RLS policies of each table are created in that table's migration.

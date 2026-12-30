# docs/architecture — System design and governance

The *how and why* of the architecture. Key documents:

- **`db-governance.md`** — how the database is governed today: roles, schemas, extensions,
  row-level security, audit, two approvers and maintenance.
- **`multi-tenancy.md`** — hierarchical multi-tenancy (tenant tree, subtree policy, `ltree`).

> Read them **before** you touch the database. The RLS policies of each table are created in that table's migration.

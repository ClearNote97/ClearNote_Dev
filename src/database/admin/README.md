# src/database/admin — Data governance (bootstrap SQL)

**Idempotent** SQL that sets up governance, in numeric order (`00_`…`06_`), run by
`run-admin.sh`. Full design in `docs/architecture/db-governance.md`; manifest in
`admin-manifest.yaml`.

| File | What it does |
|---|---|
| `00_create_extensions.sql` | Extensions (pgcrypto, pgaudit, pg_cron…). |
| `01_create_roles.sql` | Least-privilege roles (no passwords). |
| `02_create_schemas.sql` | Schemas (app, admin, gold; bronze/silver commented out). |
| `03_grants.sql` | Permissions + `ALTER DEFAULT PRIVILEGES`. |
| `04_rls_policies.sql` | Row-Level Security (tenant / subtree). |
| `05_audit_triggers.sql` | Three-part audit (audit_log, job_run/step, governance_registry). |
| `06_maintenance.sql` | Maintenance (pg_partman, pg_cron, ANALYZE). |

> ⭐ Changes to RLS or audit require **two approvers**. It is off until you follow the steps in
> [`.github/CODEOWNERS`](../../../.github/CODEOWNERS).
>
> **How it is applied:** in dev, `./init.sh` (root) pipes it into the `db` container. In prod/CI,
> `APP_ENV=prod ./run-admin.sh` (a single switch, `APP_ENV`, decides where the secret lives; see `../connection.py`).

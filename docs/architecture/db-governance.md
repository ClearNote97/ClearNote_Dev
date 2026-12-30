# 🏛️ Database governance

> How the PostgreSQL database of this template is governed today, and why. The SQL that builds it is in
> [`src/database/admin/`](../../src/database/admin/README.md) (files `00` to `06`); the operational summary, in
> [`admin-manifest.yaml`](../../src/database/admin/admin-manifest.yaml). `init.sh` applies it and
> [`tests/database/`](../../tests/database/README.md) checks it against a real PostgreSQL, also on GitHub (on every push to `main` and every pull request).

## In short

- **Whoever runs the app does not own the tables.** That is why row-level security (RLS) really applies to it.
- **Each role has only what it needs.** The powerful ones stay sealed, for emergencies.
- **Everything that changes leaves a trace:** the data, the runs of the data pipelines and the rules themselves.
- **No password is in the repo:** roles are created without one, and it is assigned at deployment, from a secret.
- **`admin/` is the starting point; `migrations/` is the evolution.** The policies of each table are born in its migration.

## Roles

Nine roles (`01_create_roles.sql`). *Owner* = owns and changes the structure · *CRUD* = reads and writes data · *R* = only
reads · — = nothing.

| Role | `app` | `bronze` | `silver` | `gold` | `admin` | What it is for |
|---|---|---|---|---|---|---|
| `db_admin` | — | — | — | — | — | 🔒 Reserved for administration |
| `app_owner` | Owner | — | — | — | — | Runs the app's migrations |
| `app_user` | CRUD | — | — | — | — | **Runs the app** |
| `data_owner` | — | Owner | Owner | Owner | writes its runs | 🔒 Owns the analytical layers; emergencies |
| `data_engineer` | R | R + owner on purpose | R + owner on purpose | R | writes its runs | Ingestion and refinement |
| `data_analyst` | — | — | R + owner on purpose | R + owner on purpose | writes its runs | Analytics |
| `read_external` | — | — | — | R | — | Third parties, behind the API |
| `read_internal` | — | — | — | R | — | Internal exploration |
| `audit_owner` | — | — | — | — | Owner | The audit's notary; nobody can log in with it |

- **"Owner on purpose":** `data_engineer` and `data_analyst` are members of `data_owner` **without inheriting** its privileges. To
  create or write in the analytical layers they take on the role explicitly (`SET ROLE data_owner`; in the app,
  `session.set_local_role`). With inheritance, PostgreSQL would treat them as owners and they would skip RLS.
- **`app_user` is audited without access to `admin`:** the audit trigger runs as `audit_owner` (`SECURITY DEFINER`), so the
  app can neither read nor delete its own trail.
- **Future tables inherit the permissions** (`ALTER DEFAULT PRIVILEGES`), and `PUBLIC` loses its own on the `public` schema.

If there are many users one day: group roles without login that hold the permissions, and login roles that are members.

## Which account each thing connects with

A superuser skips RLS, even with `FORCE`. That is why nothing works as one except governance:

| What | Role | In development | In production |
|---|---|---|---|
| Governance (`00` to `06`) | the server's superuser | `DB_USER` | the administrator's account |
| Migrations (Alembic) | `app_owner` | `DB_USER` connects and continues as `app_owner` | its own account |
| The app | `app_user` | `DB_USER` connects and continues as `app_user` | its own account |

In development there is a single password, and `connection.avoid_superuser()` changes the role when it connects. **In production, each
process connects directly with its account,** so that a bug in the app has no superuser behind it:

1. Assign the passwords, connected as superuser: `ALTER ROLE app_owner PASSWORD '…';` and `ALTER ROLE app_user PASSWORD '…';`
2. Give each process its `DB_USER` (`app_owner` for the migrations, `app_user` for the app) and its password as a secret, in the file
   that `DB_PASSWORD_FILE` names.

A migration that needs a superuser (to create an extension) does it between `RESET ROLE` and `SET ROLE app_owner`; in production, the
administrator runs it. **If your project already had tables,** they belong to `DB_USER` and the migrations will say "must be owner":
give them to their owner (`ALTER TABLE app.<table> OWNER TO app_owner;`, also `app.alembic_version`) and run `03_grants.sql` again.

## Schemas

| Schema | Content | At startup |
|---|---|---|
| `app` | What the application uses daily | active |
| `admin` | Governance and audit; the strictest zone | active |
| `gold` | Business results: **the only thing read from outside** | active |
| `bronze` | Data as it arrived (a copy of `app` and external sources) | commented out in `02` and `03` |
| `silver` | Clean, unified data | commented out in `02` and `03` |

`public` is not used for tables. If internal exploration needs raw data, it is copied to `gold`; `silver` is not opened.

**Where they live can change without redesigning.** Level 1 (the template): everything in one database. Level 2: two databases,
operational (`app`, `admin`) and analytical (`bronze`, `silver`, `gold`), joined with `postgres_fdw` or a pipeline. Level 3:
separate servers. The permissions above already work at level 1; separating is for performance or isolation.

## Extensions

- **Active:** `pgcrypto`, `pg_stat_statements` (which queries take longest), `pgaudit` (structure and permission changes, to the server log) and
  `pg_cron` (scheduled jobs). The image in [`infra/db/`](../../infra/db/README.md) installs the last two.
- **Ready to uncomment in `00`:** `pg_trgm` (fuzzy search), `pg_partman` (automatic partitions),
  `postgres_fdw`, `pg_graphql`. `ltree` (tenant tree) comes with the tenants
  module. TimescaleDB requires another image: see `docker-compose.yml`.

## Row-level security and tenants

The full design is in [`multi-tenancy.md`](./multi-tenancy.md). `04_rls_policies.sql` creates only the function that reads the
tenant of the session; each policy is created in the migration of its table. Three rules, checked by the smoke test and by tests:

1. Memberships in `data_owner` without inheritance.
2. Every table with RLS also has `FORCE ROW LEVEL SECURITY`.
3. Every view that others read is created `WITH (security_invoker = true)`; otherwise it queries as its owner and skips RLS.

`data_engineer` sees everything only if its session is at the root tenant. No role has `BYPASSRLS`.

## Who reads the data, and how

The logic lives in the application (`use_cases`), not in the database. The way out depends on **who reads**:

- **Internal** (own modules and dashboards): can read `gold` directly, or through `pg_graphql`/PostgREST. RLS authorizes.
- **External** (third parties): always through an own API, with its contract in `spec/contracts/`. The database schema is never
  exposed to the outside.

## Audit

Three records in the `admin` schema (`05_audit_triggers.sql`), each with one purpose:

| Record | What it stores | Can it be changed? |
|---|---|---|
| `audit_log` | Each row inserted, changed or deleted in an audited table: before, after, role, user and tenant | No: it only grows |
| `job_run` / `job_step` | Each pipeline run and each of its steps: `running`, `success` or `failed`, rows and error | Yes: the run updates its status |
| `governance_registry` | Each change to a policy, a permission or a table, with who made it | Only to close a version, once |

- **It is turned on per table,** in its migration: `SELECT admin.enable_audit('app.sales');`. A table without that line is **not**
  audited.
- **The real user:** in each transaction the app calls `session.set_local_tenant` (for RLS and the audit) and
  `session.set_local_user` (for the audit). Without the second one, the change is recorded without the person.
- **Personal data is redacted before it is stored:** `admin.pii_columns` says which columns are omitted, masked or replaced by
  their hash. A hash hides, but it does not make the data anonymous
  ([CB-024](../standard/rules/CB-024.md)).
- **`v_execution_timeline`** joins the first two in a single view.

**What it does not cover,** so nobody counts on it:

- `TRUNCATE` on an audited table and reads (`SELECT`) do not reach `audit_log`. If you need them, add
  `write` or `read` to `pgaudit.log` in `docker-compose.yml`.
- Role changes (`CREATE ROLE`…) are not captured, because PostgreSQL does not allow it: they are recorded by hand. For `GRANT` and
  `REVOKE`, the command is recorded, but not on which object; the
  full statement is in the server log.
- It protects against mistakes and against the app's roles, **not against a superuser.** In regulated projects, the audit is also
  sent to external storage that the administrator does not control.

**Identity of people:** each person has an internal identifier (`person_id`) and their documents are kept separately, with their
dates. Analytics and the audit use the identifier, so a person can be anonymized without breaking the history.

## Two approvers

> ⭐ **Every change that disables or alters RLS or the audit needs the approval of two people.**

It is a process rule: PostgreSQL does not enforce it, and **it does not come turned on**. A template cannot bring it, because it
depends on your GitHub repository and your team. To turn it on, follow the steps in
[`.github/CODEOWNERS`](../../.github/CODEOWNERS). Until then it depends on discipline, and `governance_registry` shows what was
changed. If you work alone, record the exception as a [decision](../decisions/README.md).

## Maintenance

`06_maintenance.sql` is a recipe book: everything in it is commented out, because it depends on each project.

- **Partitions:** `audit_log` is ready to be split by month. Until you turn on `pg_partman`, everything goes to one partition and
  nothing is purged.
- **Suggested retention:** 24 months for `audit_log` and 90 days for the runs. Your compliance rules decide.
- **Scheduled jobs** (`pg_cron`): analytics refresh and partition maintenance, each with its own role.
- **After fully reloading a `gold` table,** `ANALYZE` at the end, so the dashboards stay fast.

## Logs outside the database

The logs of the PostgreSQL server (including `pgaudit`), the app, the containers and nginx belong to the deployment, not to this
SQL: they need rotation, a retention period and, optionally, a place that gathers them. The template does not configure them.

## What we don't do, and why

| We don't… | Because… |
|---|---|
| run the app as the owner of the tables | the owner skips RLS |
| give `BYPASSRLS` to the data team | the root tenant gives the same view through the same rule, and leaves no exception |
| install `uuid-ossp` | PostgreSQL 18 already generates identifiers (`gen_random_uuid()`, `uuidv7()`) |
| read customer files with `file_fdw` | loading them is an app module: it validates and then writes to `bronze` |
| replicate with `pglogical` | the native replication does it |
| keep every table's full history | only for state, reference and governance tables ([principle 5](../../spec/constitution/01_principles.md)) |

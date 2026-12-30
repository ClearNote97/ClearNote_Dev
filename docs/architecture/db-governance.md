# 🏛️ Database governance — design (living process)

> **Working doc.** We build the PostgreSQL governance **step by step**, from the general to the specific,
> until the template's documentation is consolidated. This file **is consolidated in place**: today it is the
> design process; when finished, it is *the* architecture doc for governance.
>
> - Master plan (governance spec): [`../../src/database/admin/admin-manifest.yaml`](../../src/database/admin/admin-manifest.yaml)
> - The underlying *why*: `ACUERDOS_CLEARNOTE_DEV.md` (root of Plantillas)

## What governance "should be" (framework)

| Quality | What it means |
|---|---|
| Secure by default | secrets outside the repo, **least privilege**, audit |
| Governed | roles, schemas, RLS, ordered and idempotent migrations |
| Owner ≠ runtime | whoever **owns/migrates** (DDL) is different from whoever **runs the app** (DML) → RLS is real |
| Clear bootstrap | path clone → DB up → governance applied → app connects |
| Agnostic | no traces of any customer; the mold carries no data from a specific project |

## Improvements to the manifest (agreed)

1. Rename `3_grants.sql` → `03_grants.sql` (fixes the runner's order: `"3_"` sorts after `"06_"`).
2. Declare the boundary **`admin/` (bootstrap, once) ↔ `migrations/` (Alembic, continuous evolution)**.
3. Codify the **RLS** gotcha: the table's owner bypasses it → the app runs with a **non-owner** role.
4. Codify **idempotency** *idioms* per object type (extension `IF NOT EXISTS`, function `CREATE OR REPLACE`, role `DO` block).
5. **Template hygiene:** make `meta` generic (owner/date) and turn `related_spec_reference` into a generic example (no health domain).

## Step-by-step plan (general → specific)

1. **Role model** (incl. `app_user`) ← ✅ CLOSED
2. Schemas ← ✅ CLOSED
3. Extensions (technical base) ← ✅ CLOSED
4. Grants + final role model ← ✅ CLOSED
5. RLS + hierarchical multi-tenancy ← ✅ CLOSED (doc: `multi-tenancy.md`)
6. Audit (`audit_log` + `job_run/step` + `governance_registry`) ← ✅ CLOSED
7. Maintenance (pg_cron, pg_partman/retention, autovacuum/ANALYZE, OPS logs) ← ✅ CLOSED
8. Consolidate: manifest v2 + `run-admin.sh` + Alembic environment (`env.py`, `script.py.mako`, `alembic.ini`) ← ✅ CLOSED
9. **Execution: the 7 `.sql` files of `admin/` WRITTEN** (00-06) ← ✅ (missing: `db` image with pgaudit/pg_cron + `shared_preload_libraries`; test them on a real Postgres)

## Step 1 — Role model ✅

Root principle: **owner ≠ runtime** + **least privilege**. Five concrete roles:

| Role | LOGIN? | What for | Privileges | Owner? | Does RLS apply? |
|---|---|---|---|---|---|
| `db_admin` | bootstrap only | run the SQL in `admin/` (extensions/roles/schemas) | high (startup superuser) | — | N/A |
| `app_owner` | migrations only | **owns** schemas/tables; runs Alembic (DDL) | DDL on the app schema | **yes** | no (owner → bypasses it) |
| `app_user` | **yes (runtime)** | the role that **runs the app** | DML on the app schema | no | **yes** |
| `analytics` | yes | BI / ML / notebooks | read on `canonical`/`analytics` (+ write on `analytics`) | no | yes |
| `readonly` | yes | reporting / external reads | SELECT only | no | yes |

**Principles written next to the roles:**
- **Owner ≠ runtime:** `app_owner` owns and migrates; `app_user` runs the app → RLS is real. The app **never** runs as owner.
- **Cycle:** `app_owner` acts in setup + migrations (DDL); `app_user` on each request (DML), without DDL.
- **Security:** running as `app_user` (DML only, active RLS, no DDL) **limits the blast radius** of a bug/injection.
- **Default privileges** (`ALTER DEFAULT PRIVILEGES`) so that **future** objects inherit permissions on their own.
- **No passwords in the repo:** roles are created without a password; it is assigned at deployment (Docker secrets/vault).
  Idempotency with a `DO` block (`CREATE ROLE` has no `IF NOT EXISTS`).

### Future improvement (documented, NOT implemented): group + login roles
"Pro" pattern for scaling: **`NOLOGIN`** roles that hold the privileges (groups by function:
`grp_app_rw`, `grp_readonly`, …) + **`LOGIN`** roles that are **members** and inherit. Advantage: you manage the
privileges **only once** in the group, and adding/removing users is a matter of changing memberships. Today we use the 5
concrete roles (simpler); this pattern remains as an improvement path for when there are many users/roles.

## Step 2 — Schemas ✅

**Standard medallion naming** (bronze/silver/gold) instead of landing/raw/canonical; `gold` **absorbs** the
old `analytics`. It unifies the two flows (internal copy `app`→bronze + external ingestion) into a single pipeline.

| Schema | Content | Layer |
|---|---|---|
| `app` | operational / **OLTP** (hot) | operational |
| `admin` | governance / audit | operational |
| `bronze` | raw data (point-in-time copy of `app` + external ingestion) | analytical |
| `silver` | clean / conformed | analytical |
| `gold` | business aggregates (what dashboards read) — **replaces `analytics`** | analytical |

**Principle — logical ≠ physical:** the schemas are the **logical** design; Levels 1/2/3 are **where they live** (physical topology):
- **Level 1:** all the schemas in **one** database → trivial `app`→bronze ETL (in-DB / mat. view), free JOINs.
- **Level 2:** **two databases** (same server), cut along the seam **operational `(app+admin)` | analytical `(bronze/silver/gold)`** →
  the ETL crosses a boundary → **`postgres_fdw`** or a pipeline. `admin` travels with the operational side.
- **Level 3:** separate servers.
- **Design for the seam:** analytical access goes through `repositories`/`session` → jumping 1→2 = changing the connection, not redesigning.

**The lightweight "ETL" (Level 1):** materialized views + `pg_cron`; complex pipelines → Prefect (optional compose service).
**Do not use `public`** for the app's tables.

**Decided:** medallion **complete and documented**; the **baseline RUNS `app`+`admin`+`gold`** (`bronze`/`silver`
are **commented out** in `02_create_schemas.sql`, ready to uncomment when the pipeline is built).

### Access governance (pre-designs Steps 4 grants and 6 audit)

**Key distinction:** access control (who sees/does what) = **schemas + grants, already at Level 1**. Physical
separation (databases/servers) = isolation/performance, Level 2/3. The role rules do **NOT** need Level 2.

**Grant matrix (baseline, Level 1):**

| Role | `app` | `bronze/silver/gold` | `admin` |
|---|---|---|---|
| `app_owner` | owner (DDL) | — (or read) | — |
| `app_user` | DML | — | — (audited via trigger) |
| `analytics` | read-only | RW | — |
| `readonly` | read-only | read (`gold`) | — |
| `db_admin` / `audit` | — | — | **the only ones with access** |

**Audit without giving access to `admin`:** **`SECURITY DEFINER`** trigger (runs with its owner's privileges, e.g.
`audit_owner`) → `app_user` is **audited without having any grant** on `admin` (it cannot read or delete its own trail).

**`admin` = strictest zone.** At Level 2+ it can be **physically** separated (3-zone cut: operational |
analytical | admin) as *defense in depth*: not even a compromised superuser of the operational database can delete the audit.

## Step 3 — Extensions ✅

**Active baseline** (in `00_create_extensions.sql`): `pgcrypto` (crypto/hash) · `pg_stat_statements` (observability) ·
`pg_cron` (ETL/maintenance scheduler) · **`pgaudit`** (**statement**-level audit — complements the trigger-based audit).

**Conditional menu (commented out, each with its note):**
- `pg_trgm` — fuzzy search **via ORM** (GIN trigram index in a migration + `func.similarity`).
- `ltree` — **tenant tree** (hierarchical multi-tenancy); fast subtree queries (GiST). See `multi-tenancy.md`.
- `pg_partman` — automatic partitions; **admin/maintenance** layer (pg_cron), **NOT** app.
- `postgres_fdw` — Level 2 (bridge between databases).
- `pg_graphql` — DBaaB (see the architecture decision).
- `timescaledb` — time series (changes the base image; alternative compose service).
- Native FTS (`tsvector`) available; BM25 (`pg_search`) emerging → validate.

**Left out of the extensions:** `uuid-ossp` **removed** (native `gen_random_uuid()` in PG13+) · `pglogical` → prefer
**native** replication (PG10+), advanced · **pgBackRest** → **ops** tool (backup/PITR), not an extension ·
`file_fdw` **discarded**: ingestion of customer files is an **app module** (`use_case` → validates → loads into `bronze`), not file_fdw.

## Step 4 — Grants + FINAL role model ✅

> This model **expands and replaces** the initial 5-role sketch from Step 1. **9 roles**, one emergency owner
> per domain (not everything falls on `db_admin`).

**Notation:** OWNER = owner/DDL · CREATE+CRUD = creates objects + DML · CRUD = DML · R = SELECT · — = nothing.

| Role | `app` | `bronze` | `silver` | `gold` | `admin` | Use |
|---|---|---|---|---|---|---|
| `db_admin` | creates extensions/roles/schemas (bootstrap) | — | — | — | — | 🔒 bootstrap |
| `app_owner` | OWNER | — | — | — | — | app migrations |
| `app_user` | CRUD | — | — | — | — \* | app runtime |
| `data_owner` | — | OWNER | OWNER | OWNER | — | 🔒 break-glass |
| `data_engineer` | R | CREATE+CRUD | CREATE+CRUD | — | — | ingestion/refinement |
| `data_analyst` | — | — | R | CREATE+CRUD | — | analytics |
| `read_external` | — | — | — | R | — | external (behind the API) |
| `read_internal` | — | — | — | R | — | internal (exploration) |
| `audit_owner` | — | — | — | — | OWNER | notary of the audit |

\* `app_user` has no access to `admin`; it is audited via a `SECURITY DEFINER` trigger.

**Emergency owner per domain (break-glass):** app→`app_owner`, data→`data_owner`, admin→`audit_owner`,
bootstrap→`db_admin`. The powerful owners stay **sealed**; day-to-day work uses the narrow operators.
`data_engineer`/`data_analyst` are **members** of `data_owner` and create objects with `SET ROLE data_owner`
(so that in an emergency `data_owner` can manage them).

**`read_external` vs `read_internal`:** same base grant (`gold` R); they differ in **RLS/access** (Step 5).
**`gold` = the only consumption surface**: if the internal side needs raw data, it is **copied to `gold`**; `silver` is not opened.

**Grant idioms (they go in `03_grants.sql`):**
- `REVOKE ALL ON SCHEMA public FROM PUBLIC` — start from zero, grant explicitly.
- `GRANT USAGE ON SCHEMA ...` + table privileges per role (according to the matrix).
- 🔑 `ALTER DEFAULT PRIVILEGES FOR ROLE <owner> IN SCHEMA ...` — so that **future** tables inherit permissions on their own.
- **Sequences:** `GRANT USAGE ON ... SEQUENCES` (otherwise, an `INSERT` with an auto-increment id fails).
- **Functions:** `REVOKE EXECUTE ... FROM PUBLIC` and grant explicitly.
- **Pending for Step 5:** `data_engineer` may need `BYPASSRLS` to copy `app`→`bronze` in full.

## Architecture decision — DBaaB by trust boundary

**Backbone = clean architecture** (`use_cases` own the logic). "DB as a Backend" is adopted **only at one edge**,
cut along the **trust boundary** (not by read/write):
- **Internal** (modules, dashboards, own products) → **DBaaB**: `pg_graphql`/PostgREST on `gold` (flexible reads, low boilerplate; RLS authorizes).
- **External** (third parties, integrations) → **own API (FastAPI) with its contract** (`spec/contracts/`). **Never** expose the DB schema to the outside (contract stability, security, decoupling).
- Group A extensions = internal superpowers (via ORM/migrations), neutral to the architecture.
- `pg_partman` + pgBackRest = **admin/ops** layer (DB/infra), never the app.

**Exposure rule:** every view that third parties read (schema `api`, views on `gold`, whatever PostgREST or
`pg_graphql` serve) is created `WITH (security_invoker = true)`. A normal view queries with the permissions of **its owner**, and
RLS does not apply to the reader. Cost: the reader needs `SELECT` on the underlying table (in `gold` it already has it), which is
why `bronze`/`silver` are not exposed this way. The `smoke-test` watches the rule and `tests/database/` tests it with data.

## Step 6 — Audit (in progress)

**Three legs:** trigger `fn_audit`→`admin.audit_log` (data changes) · `pgaudit` (statements→server log) ·
event trigger→`admin.governance_registry` (changes to the rules, **bitemporal**).

### Schema of `admin.audit_log` ✅ (append-only, IMMUTABLE, partitioned by `occurred_at`)

| Column | Type | What |
|---|---|---|
| `audit_id` | bigint/uuid | event id |
| `occurred_at` | timestamptz | when (partition key) |
| `txid` | bigint | groups the transaction |
| `db_role` | text | DB role (`session_user`) |
| `app_user_id` | uuid | REAL user (`app.current_user_id`) |
| `tenant_id` | uuid | tenant (`app.current_tenant`) |
| `schema_name`/`table_name` | text | which object |
| `operation` | text | INSERT/UPDATE/DELETE/TRUNCATE |
| `row_pk` | jsonb | PK of the row |
| `old_data`/`new_data` | jsonb | before/after (PII redacted) |

- **Immutable:** only the trigger (as `audit_owner`, SECURITY DEFINER) inserts; nobody can UPDATE/DELETE; only `audit_owner`/`db_admin` can read.
- **NOT bitemporal** (append-only event log, monotemporal); what is bitemporal is `governance_registry`.

### The real "who" ✅ — session context convention
The app sets **per request** (and this serves RLS **and** audit):
`SET LOCAL app.current_tenant = ...` + `SET LOCAL app.current_user_id = ...`.
The trigger reads `current_setting('app.current_user_id', true)`, `current_setting('app.current_tenant', true)`, `session_user`.
→ **One convention, two uses:** RLS (what you see) + audit (who you were).

### Audit family ✅ — two purposes, dedicated tables
- **`admin.audit_log`** — **DATA** changes (`app`, row by row): I/U/D/TRUNCATE; `old_data`/`new_data` full row
  (PII redacted) + optional `changed_fields`; `layer` field. (U/D will be rare by design.)
- **`admin.job_run`** + **`admin.job_step`** — **EXECUTION** of the analytics (bronze/silver/gold). Pattern
  *1 job → orchestrator SP → child SPs*: `job_run` (run) is the parent of `job_step` (each SP: `status`,
  `rows_affected`, `error_message`) → **pinpoints the step that failed**. Consistent with the
  [job log](../contract/sql/jobs.md) (RUNNING/SUCCESS/FAILURE).
- **View `admin.v_execution_timeline`** — joins audit_log + job_run + job_step (the "single panel" without forcing a single table).
- Everything in `admin`, append-only, monotemporal.

### Scope / operations / format / PII ✅
- **Scope:** `app`→`audit_log` (row); `bronze/silver/gold`→`job_run`/`job_step`; `admin`→`governance_registry` (it does not audit itself).
- **Operations (row):** I/U/D + TRUNCATE. SELECT → `pgaudit`.
- **Format:** full row `old`/`new` JSONB + optional `changed_fields`.
- **PII:** `admin.pii_columns(schema, table, column, strategy: omit|mask|hash)`, **bitemporal**. The trigger redacts when it builds the JSONB.

### Identity and anonymization (app pattern, complementary to PII) ✅
- Stable **`person_id` surrogate** + **versioned documents** (bitemporal, e.g. RC→TI→CC). Analytics/audit
  use the surrogate (anonymous); the real PII stays isolated in `app` + redacted.
- **Startup convention:** when development starts, model the **identity of the actors** (people/customers/employees/suppliers)
  + what needs **bitemporal PII traceability**. (Next to the "does it go bitemporal?" rule per table.)

### `admin.governance_registry` ✅ — ledger of the RULES (bitemporal, self-written)
- Audits the **rules** (not the data): `CREATE/ALTER/DROP POLICY`, `ENABLE/DISABLE RLS`, `GRANT/REVOKE`, `CREATE/ALTER ROLE`, ownership.
- **Auto-populated by a DDL EVENT TRIGGER** (`ddl_command_end`) → nobody can forget to record a rule.
- Columns: `registry_id`, `change_type`, `object`, `command_tag`, `actor`, `rule_snapshot` (jsonb read from the catalog),
  `valid_from`/`valid_to` + `recorded_at`/`superseded_at` (**bitemporal**).
- **Honest limitation:** the event trigger gives command + object; the full definition is stored as `rule_snapshot`
  (queried from `pg_policies`, etc. at capture time). It does **NOT enforce** (the policies live attached to their tables) — it is **visibility**.

### ⭐ Highlighted good practice — 2-approver rule ✅
> **Every change that DISABLES or ALTERS RLS or audit requires TWO human approvers.**
- It is a **process** rule, not a DB mechanism.
- It is **enforced in the repo** (branch protection + `CODEOWNERS` on `admin/`, RLS and audit), **not** in Postgres.
- **It is a good practice *suggested* by the template** → it is raised to the **manifest** (Step 8) and to **`spec/constitution/01_principles.md`**.

**Step 6 CLOSED** ✅ — three logs, three purposes: `audit_log` (data), `job_run/step` (execution), `governance_registry` (rules).

## Step 7 — Maintenance ✅

All the SQL lives in `06_maintenance.sql` (admin bootstrap).

- **`pg_cron`** (requires `shared_preload_libraries='pg_cron'` on the server → `Dockerfile`/`compose`): schedules the
  **analytics refresh** (orchestrator job → `job_run/step`; nightly by default, configurable), the **maintenance of
  `pg_partman`** and **housekeeping** (`ANALYZE`, view refresh). Each job runs **with its role** (refresh=`data_engineer`/`data_analyst`; partitions=owner).
- **`pg_partman` + retention:** `audit_log` partitioned monthly (creates the future ones, purges the old ones with a partition `DROP`).
  Default retention (set by **compliance**): `audit_log` ~**24m**, `job_run/step` ~**90d**. **PII redaction makes long retention possible** without privacy risk.
- **Autovacuum + `ANALYZE`:** autovacuum does most of the work; **explicit `ANALYZE` after full reloads of `gold`** (fresh stats → fast dashboard); tune thresholds on hot tables (`audit_log`) if needed.
- **Logs outside the DB → OPS** (see below).

## Reminder — logs (two worlds) [for Step 7 / OPS layer]

- **Inside the DB:** `admin.audit_log` → maintenance with **pg_partman + retention** (Step 7).
- **Outside the DB (OPS):** log of the **Postgres server** (incl. **`pgaudit`** and slow queries), log of the **app** (Python),
  **container** logs (db/app/nginx), **nginx**. They are handled with: **rotation** (size/time + compress),
  **retention** (30/90 days according to compliance), **level** (prod ≠ `DEBUG`), and optional **aggregation** (Loki/ELK).
- **Where it lives:** **OPS/deployment** layer (`docker-compose` logging drivers, nginx/postgres config) — sibling of pgBackRest, NOT DB governance. It is detailed when the compose file is touched.

## Closed decisions
- **[Step 1] Role model:** 5 concrete roles (`db_admin`, `app_owner`, `app_user`, `analytics`, `readonly`),
  owner≠runtime principle, default privileges, no passwords in the repo. Group+login pattern documented for the future.
- **[Step 2] Schemas:** **bronze/silver/gold** naming (standard; `gold` absorbs `analytics`).
  Operational=`app`+`admin`, analytical=medallion. **Ladder = same logic, different physical location**
  (Level 1 one database → Level 2 two databases cut by operational|analytical with `postgres_fdw` → Level 3 servers).
  Design behind `repositories`/`session` so that the 1→2 jump means changing the connection. Do not use `public`.
  `analytics` = point-in-time copy of `app` via ETL (mat. views+pg_cron, or Prefect). Baseline granularity: pending.
- **[Access governance]** Access control by **grants at Level 1** (≠ physical separation). Matrix defined
  (`app_owner`/`app_user`/`analytics`/`readonly`/`admin`); audit via **`SECURITY DEFINER`** trigger (app roles with
  zero access to `admin`); `admin` physically separable at Level 2+ (3 zones) for audit integrity. Pre-designs Steps 4 and 6.
- **[Step 3] Extensions:** baseline `pgcrypto`+`pg_stat_statements`+`pg_cron`+**`pgaudit`**; conditional menu commented out
  (pg_trgm, pg_partman, postgres_fdw, pg_graphql, timescaledb, FTS/BM25). Remove `uuid-ossp`; `pglogical`→native; pgBackRest=ops; `file_fdw` discarded (ingestion = app module).
- **[Architecture] DBaaB by trust boundary:** clean architecture as the base; **internal = DBaaB** (`pg_graphql` on `gold`),
  **external = own API (FastAPI) with a contract**. Never expose the schema to the outside. `pg_partman`+pgBackRest = admin/ops.
- **[Governance — bitemporality]** `bitemporal-by-design` convention **limited** to **governance / state / reference** tables
  (NOT high-turnover operational ones). **Hard rule:** when you create a table of that type, mandatory stop "does it go bitemporal?" with
  arguments for/against (criterion: principle 5 of the [constitution](../../spec/constitution/01_principles.md)). Implementation: columns `valid_from/valid_to`+`recorded_at/superseded_at` + versioning
  triggers + "current" views; combined with pg_partman + retention because of the volume.
- **[Governance — registry]** `admin.governance_registry` **bitemporal**, **auto-populated by a DDL EVENT TRIGGER**
  (captures `CREATE POLICY`/`GRANT`/governance changes) → single ledger, self-written, time-travel-able. It does not
  enforce (the policies attached to their tables do that); it gives the **single panel** of visibility.
- **[Step 4] Grants + roles (FINAL, 9 roles):** `db_admin`/`app_owner`/`app_user`/`data_owner`/`data_engineer`/`data_analyst`/`read_external`/`read_internal`/`audit_owner`.
  One break-glass owner per domain; narrow operators for day-to-day work. `REVOKE public` + `ALTER DEFAULT PRIVILEGES` + sequences/functions.
  `read_ext`≠`read_int` by RLS/access (same base grant). `data_engineer` possible `BYPASSRLS` (Step 5).
- **[Step 5] RLS + HIERARCHICAL multi-tenancy** (own doc: [`multi-tenancy.md`](./multi-tenancy.md)): **tenant tree**
  (`app.tenants` bitemporal, `ltree`); **a single** subtree policy on `app`+`gold`; identity via `SET LOCAL app.current_tenant`.
  **Role = capability/path; position in the tree = scope.** `read_external`(API)/`read_internal`(direct) separated by path
  (it feeds back, it does not replace). `data_engineer` at the **root position** → sees everything through the same policy (**without `BYPASSRLS`**).
  Module that can be enabled (single-tenant leaves it out).
- **[Step 6] Audit — three logs:** `admin.audit_log` (**data** changes in `app`, row, monotemporal, PII redacted via
  `admin.pii_columns` omit/mask/hash bitemporal) + `admin.job_run`/`admin.job_step` (analytics **execution** run→step,
  pinpoints the failed step) + unifying view `v_execution_timeline`. Trigger `fn_audit` `SECURITY DEFINER`; real "who"
  via `app.current_user_id`/`app.current_tenant`. Identity: `person_id` surrogate + versioned documents (bitemporal) → anonymization by design.
- **[Step 6] `governance_registry`:** **bitemporal** ledger of the rules, **self-written by a DDL event trigger**
  (policies/grants/roles), with `rule_snapshot`; visibility only, no enforcement.
- **[⭐ Good practice] 2-approver rule:** disabling/altering RLS or audit ⇒ 2 human approvers; enforced in the
  repo (branch protection + CODEOWNERS). It is raised to the manifest + `01_principles.md`. **Good practice suggested by the template.**
- **[Startup conventions]** when development starts: (a) "does this table go bitemporal?" (state/reference/governance);
  (b) model the identity of the actors + bitemporal PII traceability.
- **[Step 7] Maintenance:** `pg_cron` (schedules refresh + partman + housekeeping, each job with its role; requires
  `shared_preload_libraries`) · `pg_partman` + retention (audit ~24m / execution ~90d, configurable by compliance;
  PII redaction makes long retention possible) · autovacuum + `ANALYZE` after a full reload of `gold` · OPS logs apart. Everything in `06_maintenance.sql`.
- **[Step 8] Consolidate — ARTIFACTS WRITTEN:** `admin-manifest.yaml` v2 (agnostic, with the principles, the 7 files,
  CI checks incl. 2-approvers, dev/prod secrets) · `run-admin.sh` (idempotent, order `[0-9][0-9]_*.sql`, `ON_ERROR_STOP`,
  connection decided by **`APP_ENV`** — secret by file in dev/prod, without commenting/uncommenting) · Alembic environment
  (`alembic.ini` without a plain-text URL, `env.py` resolves the URL via **`connection.py`** — the SAME one as the app —
  `SQLModel.metadata` + `version_table_schema='app'`, `script.py.mako`). Renamed `3_grants.sql`→`03_grants.sql`.
  **Baseline:** complete medallion documented, runs `app`+`admin`+`gold` (bronze/silver commented out).
- **[Startup] Root `init.sh` (dev):** build+up+`--wait` → governance (SQL piped to the `db` container) → `uv` deps →
  `alembic upgrade head`. Everything revolves around **`APP_ENV`** (`connection.py` = single source of connection and secrets; `init.sh` dev only).
- **[Execution] The 7 `.sql` files of `admin/` WRITTEN** (00 extensions · 01 roles/DO blocks · 02 schemas · 03 grants+default privileges ·
  04 cross-cutting RLS helper + multi-tenancy pattern · 05 audit trio + PII + event trigger · 06 maintenance/recipe book). 522 lines.
  **Really pending:** image of the `db` service with the `pgaudit`/`pg_cron` packages + `shared_preload_libraries`; and **testing** the SQL against a real Postgres (nothing has been run).

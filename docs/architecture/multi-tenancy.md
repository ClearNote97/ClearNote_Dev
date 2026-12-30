# 🏢 Hierarchical multi-tenancy — model and RLS

> How the platform **isolates each customer's data** on shared schemas, with a **tenant tree**
> and **a single RLS policy per subtree**. Architecture doc (descriptive: *how and why*).
> The decisions and their context live in [`db-governance.md`](./db-governance.md).

## Core idea

Tenants form a **tree**: the **platform** (root) → **customers** → **sub-units/branches** (children).
There is **a single** visibility rule:

> **Everyone sees their own subtree** (themselves + their descendants).

| Who | Position in the tree | Sees |
|---|---|---|
| Platform (the developers) | root | **everything** (everyone is a descendant) |
| Customer (Store A, head office) | node | A + its branches |
| Branch (A-North) | leaf | only A-North |

**Flat** multi-tenancy is a special case: a 2-level tree (root + customers). That is why this policy covers both.

## Pieces

1. **Table `app.tenants`** — the tree: `id (uuid)`, `parent_id`, `path (ltree)`, `name`, `type`.
   It is **state/reference** → **bitemporal** (it lets you reconstruct "who was a child of whom, and when").
2. **Transaction context** — after authenticating the user, the app sets it on each request with
   `session.set_local_tenant(s, tenant_id)` (`set_config(..., true)`: it lasts only for the transaction). It is the
   **only** authorized point.
3. **Function `admin.current_subtree()`** — returns the session's tenant and all its descendants (via `ltree`, fast and
   indexed with GiST). It is created in the module's migration; the text is ready in `04_rls_policies.sql`.
4. **Single RLS policy** (in `app` and `gold`):
   ```sql
   USING (tenant_id IN (SELECT admin.current_subtree()))
   ```

## Example

```
platform
├── store_a
│   ├── a_north
│   └── a_south
└── store_b
```

- **María** (session = `a_north`) → sees **only `a_north`**.
- **Manager of Store A** (session = `store_a`) → sees **`a` + `a_north` + `a_south`**.
- **The platform** (session = `platform`, root) → sees **everything**.
- **An external user from Store B** (behind the API, session = `store_b`) → sees **only `b`**.

## Role ≠ scope (they are orthogonal)

- The **role** (`app_user`, `read_external`, `read_internal`, …) defines the **capability** (CRUD vs. read) and the
  **path** (direct vs. API).
- The **position in the tree** (the session's `current_tenant`) defines the **scope** (which subtree).
- `read_external` (behind the API) and `read_internal` (direct) **stay separate by access path**: the RLS is the
  same, but the path **feeds back** into governance (different auditing and scoping).
- **`data_engineer`** operates at the **root position** → sees everything through the **same** policy (NOT `BYPASSRLS`):
  one rule, no exemptions. It does not inherit the privileges of `data_owner` either (membership `WITH INHERIT FALSE`):
  without a tenant context, it sees zero rows.

## Where RLS applies

- **`app`** (operational) and **`gold`** (external consumption) → subtree policy.
- **`bronze`/`silver`** → no (internal kitchen): access is decided by the grants in `03_grants.sql`.
- **`admin`** → no (controlled by grants).

## When to enable it

It is a **module that is ready and documented, not forced.** A **single-tenant** project can leave it out. For
multi-customer apps (the typical case), you enable: the `app.tenants` table + the `ltree` extension + the subtree policy.

> The app works as `app_user`, also in development, because RLS does not apply to a superuser. See
> [which account each thing connects with](./db-governance.md#which-account-each-thing-connects-with).

## The three rules that hold up the wall

Each one closes a leak that was reproduced on PostgreSQL 18 (`tests/database/test_rls_isolation.py` checks them):

| Rule | Without it… |
|---|---|
| Membership in `data_owner` **without inheritance** (`01_create_roles.sql`) | the member counts as owner of the tables and bypasses RLS |
| **`FORCE ROW LEVEL SECURITY`** on every table with a policy | whoever acts as owner (or a view of theirs) sees everything; an owner that must write gets an explicit policy |
| Exposed views with **`security_invoker = true`** | the view queries as its owner and the reader sees rows from other tenants |

## Two isolation models (and when to use each)

| Model | The wall is… | When |
|---|---|---|
| **Shared tables + `ltree` tree + RLS** (the one in this document) | a policy | Many small or medium tenants; a single schema that evolves for everyone |
| **One database per tenant** | the database itself | A few tenants that are heavy, regulated or contractually require physical separation |

In the database-per-tenant model the `ltree` tree is still useful, but for the hierarchy of **units inside**
the tenant (holding → companies → sites). Roles belong to the **server** (they are global), so `admin/` is applied
the same way; migrations run once per database, and `pg_cron` schedules the others with `cron.schedule_in_database`.

> **Be careful with the term.** A *tenant* is **whoever contracts the platform**. Do not confuse it with the
> **institution of origin** of a piece of data (who reported or produced it): that is a column of the data, not an access wall.

## Implementation notes

- Index `path` with **GiST** so that the subtree check does not weigh on every query.
- The app is **responsible** for setting the correct `current_tenant` after login; **RLS enforces it** (it is the force that
  cannot be forgotten).
- The context is set **per transaction**, never per session: with a connection pool, a session-level `SET` stays
  attached and the next request inherits the previous tenant.
- Because the hierarchy is bitemporal, a reorganization (moving a branch to another customer) stays **audited and
  reconstructible**.

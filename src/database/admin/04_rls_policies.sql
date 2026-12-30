-- =============================================================================
-- 04_rls_policies.sql — RLS: cross-cutting helpers (idempotent)
-- =============================================================================
-- Doc: docs/architecture/multi-tenancy.md
--
-- IMPORTANT BOUNDARY:
--   * Here (bootstrap) goes ONLY what is cross-cutting and independent of tables: the context helper.
--   * The per-table POLICIES and the subtree helper depend on `app.tenants` (a migration
--     table) -> they live in the MIGRATION of the multi-tenancy module (born with their table).
--   * Multi-tenancy is a MODULE: it needs `ltree` + `app.tenants`. A single-tenant project skips it.
--
-- Golden rules:
--   * The OWNER skips RLS -> the app runs as a NON-owner role (app_user).
--   * FORCE ROW LEVEL SECURITY on EVERY table with a policy (mandatory, not "maximum strictness").
--     Without FORCE, whoever acts as owner (SET ROLE, or a view it owns) silently sees everything.
--     With FORCE, if the owner must write (pipeline, backfill), it gets an EXPLICIT policy:
--     its access stays visible in pg_policies and recorded in governance_registry.
--   * Views exposed to readers (schema api, views on gold): WITH (security_invoker = true).
--     A normal view queries as ITS owner and RLS does not apply to the reader. Cost: the reader
--     needs SELECT on the underlying table (in gold it already has it; do not expose bronze/silver so).
--   * The tenant is set ONLY per transaction: session.set_local_tenant() (set_config(..., true)).
--     A session-level SET stays stuck on the pool connection and the next request inherits it.
--   * "deny by default": once RLS is on, if no policy applies to the role, it sees ZERO rows
--     (and if the context is missing, current_tenant() is NULL -> zero rows: fails closed).
-- =============================================================================

-- --- Cross-cutting helper: the tenant of the session context (the app sets it after auth) ---
-- It depends on no table -> safe to create in the bootstrap.
CREATE OR REPLACE FUNCTION admin.current_tenant()
RETURNS uuid
LANGUAGE sql STABLE
AS $$
  SELECT nullif(current_setting('app.current_tenant', true), '')::uuid;
$$;

-- Policies are evaluated with the permissions of WHOEVER QUERIES (and the table owner creates them):
-- all of them need USAGE on admin to resolve the function and EXECUTE on it. USAGE gives no
-- access to the admin tables (they have no grants), it only allows naming their objects.
-- audit_owner calls it from fn_audit (SECURITY DEFINER): without EXECUTE, auditing a write would fail.
GRANT USAGE ON SCHEMA admin
  TO app_owner, app_user, data_owner, read_external, read_internal, data_engineer, data_analyst;
REVOKE EXECUTE ON FUNCTION admin.current_tenant() FROM PUBLIC;
GRANT  EXECUTE ON FUNCTION admin.current_tenant()
  TO app_owner, app_user, data_owner, read_external, read_internal, data_engineer, data_analyst, audit_owner;

-- =============================================================================
-- MULTI-TENANCY MODULE — reference of what the MIGRATION adds (NOT run here)
-- =============================================================================
-- tests/database/test_tenant_module.py runs these very lines: if you change them, it tells you.
--
-- 1) Extension (as superuser) + tenant tree table (as app_owner). ltree goes in `app`, not in `public`:
--    the function in 2) only looks in the schemas of its search_path.
--      CREATE EXTENSION IF NOT EXISTS ltree SCHEMA app;
--      SET ROLE app_owner;
--      CREATE TABLE app.tenants (
--        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
--        parent_id uuid REFERENCES app.tenants(id),
--        path app.ltree NOT NULL,
--        name text NOT NULL
--        -- (+ bitemporal columns: valid_from/valid_to, recorded_at/superseded_at)
--      );
--      CREATE INDEX ON app.tenants USING gist (path);   -- fast subtree
--      RESET ROLE;
--
-- 2) Subtree helper, as superuser (SECURITY DEFINER: readers do NOT access app.tenants;
--    it reads the tree "in the name of app_owner" to compute the subtree of whoever asks):
--      CREATE OR REPLACE FUNCTION admin.current_subtree()
--      RETURNS SETOF uuid LANGUAGE sql STABLE
--      SECURITY DEFINER SET search_path = admin, app, pg_temp
--      AS $fn$
--        SELECT t.id FROM app.tenants t
--        WHERE t.path <@ (SELECT path FROM app.tenants WHERE id = admin.current_tenant());
--      $fn$;
--      ALTER FUNCTION admin.current_subtree() OWNER TO app_owner;   -- minimal owner, not superuser
--      REVOKE EXECUTE ON FUNCTION admin.current_subtree() FROM PUBLIC;
--      GRANT  EXECUTE ON FUNCTION admin.current_subtree()
--        TO app_user, data_owner, read_external, read_internal, data_engineer, data_analyst;
--
-- 3) Policy per table (in the migration of EACH table with a tenant, as its owner):
--    -- operational (app):
--      ALTER TABLE app.<table> ENABLE ROW LEVEL SECURITY;
--      ALTER TABLE app.<table> FORCE  ROW LEVEL SECURITY;
--      CREATE POLICY <table>_subtree ON app.<table>
--        USING      (tenant_id IN (SELECT admin.current_subtree()))
--        WITH CHECK (tenant_id IN (SELECT admin.current_subtree()));   -- no inserts for another tenant
--    -- analytical product (gold) for external users:
--      ALTER TABLE gold.<table> ENABLE ROW LEVEL SECURITY;
--      ALTER TABLE gold.<table> FORCE  ROW LEVEL SECURITY;
--      CREATE POLICY <table>_subtree ON gold.<table>
--        FOR SELECT USING (tenant_id IN (SELECT admin.current_subtree()));
--      CREATE POLICY <table>_internal ON gold.<table>       -- cross-tenant exploration (OR-ed)
--        FOR SELECT TO read_internal USING (true);
--      CREATE POLICY <table>_owner ON gold.<table>          -- the pipeline writes as owner
--        TO data_owner USING (true) WITH CHECK (true);       --   (explicit: FORCE requires it)
--
-- 4) View exposed to readers (schema api or on gold):
--      CREATE VIEW api.<view> WITH (security_invoker = true) AS SELECT ... FROM gold.<table>;
--
-- Notes:
--   * data_engineer sees EVERYTHING by connecting with app.current_tenant = ROOT tenant (full subtree).
--     No BYPASSRLS and no inheritance from the owner (01): without tenant context it sees zero rows.
--   * Verification: tests/database/test_rls_isolation.py (memberships, FORCE, views, canary).
-- =============================================================================

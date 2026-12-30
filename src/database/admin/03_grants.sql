-- =============================================================================
-- 03_grants.sql — Grants + default privileges (idempotent)
-- =============================================================================
-- Full matrix: docs/architecture/db-governance.md
-- The owners (app_owner->app, data_owner->gold/bronze/silver, audit_owner->admin) already have
-- full control through the schema AUTHORIZATION (02). Here we grant to the NON-owners.
-- Principle: start from zero (revoke public) and grant EXPLICITLY. Everything is idempotent.
-- =============================================================================

-- --- 0) Hygiene: remove the broad permissions of PUBLIC ---
REVOKE ALL ON SCHEMA public FROM PUBLIC;
-- With TimescaleDB (its extension lives in public), whoever creates hypertables needs to see it:
-- GRANT USAGE ON SCHEMA public TO data_owner, app_owner;

-- =============================================================================
-- SCHEMA app  (owner: app_owner)
-- =============================================================================
GRANT USAGE ON SCHEMA app TO app_user, data_engineer;

-- app_user: full DML (runtime; subject to RLS)
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES    IN SCHEMA app TO app_user;
GRANT USAGE, SELECT                  ON ALL SEQUENCES IN SCHEMA app TO app_user;  -- auto-increment IDs

-- data_engineer: read-only on app (to ingest into bronze)
GRANT SELECT ON ALL TABLES IN SCHEMA app TO data_engineer;

-- FUTURE tables/sequences inherit permissions on their own (app_owner creates them in migrations)
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT USAGE, SELECT ON SEQUENCES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT SELECT ON TABLES TO data_engineer;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

-- =============================================================================
-- SCHEMA gold  (owner: data_owner) — consumed by the readers
-- =============================================================================
GRANT USAGE  ON SCHEMA gold TO read_external, read_internal, data_engineer, data_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA gold TO read_external, read_internal, data_engineer, data_analyst;

-- FUTURE gold objects inherit SELECT for the readers and the data team
ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA gold
  GRANT SELECT ON TABLES TO read_external, read_internal, data_engineer, data_analyst;
ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA gold
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

-- Data team note: data_engineer/data_analyst are members of data_owner WITHOUT inheritance (01).
--   * READ: with the explicit grants of this file, subject to RLS like any reader.
--   * CREATE / WRITE the medallion: `SET ROLE data_owner` on purpose (in the app:
--     session.set_local_role). That way data_owner owns every object and the
--     default privilege above applies. What is not granted here is not had "for free".

-- =============================================================================
-- SCHEMA bronze / silver (medallion) — uncomment together with 02
-- =============================================================================
-- Without inheritance, these grants are NECESSARY to read (they are no longer optional):
-- GRANT USAGE  ON SCHEMA bronze, silver TO data_engineer, data_analyst;
-- GRANT SELECT ON ALL TABLES IN SCHEMA bronze TO data_engineer;
-- GRANT SELECT ON ALL TABLES IN SCHEMA silver TO data_engineer, data_analyst;
-- ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA bronze GRANT SELECT ON TABLES TO data_engineer;
-- ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA silver GRANT SELECT ON TABLES TO data_engineer, data_analyst;
--   (to write into bronze/silver: SET ROLE data_owner, as above)

-- =============================================================================
-- SCHEMA admin: no grants to third parties (only audit_owner by AUTHORIZATION; and the server's superuser).
-- =============================================================================

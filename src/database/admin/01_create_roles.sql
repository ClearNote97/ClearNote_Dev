-- =============================================================================
-- 01_create_roles.sql — Roles (idempotent, NO passwords)
-- =============================================================================
-- Run as the server's superuser (POSTGRES_USER of the image). CREATE ROLE has no IF NOT EXISTS -> DO-blocks.
--
-- Principles:
--   * owner != runtime (the app runs with a NON-owner role so that RLS really applies).
--   * one "break-glass" owner per domain (not everything falls on db_admin).
--   * NO passwords here: they are assigned at deploy (ALTER ROLE ... PASSWORD from a secret).
--     A LOGIN role without a password stays "sealed" until it is provisioned.
-- =============================================================================

-- db_admin — bootstrap / administration (sealed, break-glass)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'db_admin') THEN
    CREATE ROLE db_admin LOGIN CREATEDB CREATEROLE;
  END IF;
END $$;

-- app_owner — owner of the `app` tables; runs the migrations (Alembic). NOT runtime.
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_owner') THEN
    CREATE ROLE app_owner LOGIN;
  END IF;
END $$;

-- app_user — the role the app RUNS with (DML on `app`, subject to RLS)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_user') THEN
    CREATE ROLE app_user LOGIN;
  END IF;
END $$;

-- data_owner — owner of the medallion (bronze/silver/gold); break-glass (sealed, no daily use)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'data_owner') THEN
    CREATE ROLE data_owner LOGIN;
  END IF;
END $$;

-- data_engineer — ingestion / refinement (app -> bronze -> silver)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'data_engineer') THEN
    CREATE ROLE data_engineer LOGIN;
  END IF;
END $$;

-- data_analyst — analytics (silver -> gold)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'data_analyst') THEN
    CREATE ROLE data_analyst LOGIN;
  END IF;
END $$;

-- read_external — external reads (gold only, behind the API)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'read_external') THEN
    CREATE ROLE read_external LOGIN;
  END IF;
END $$;

-- read_internal — internal reads (gold only, direct exploration)
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'read_internal') THEN
    CREATE ROLE read_internal LOGIN;
  END IF;
END $$;

-- audit_owner — the audit "notary": owner of fn_audit (SECURITY DEFINER) and of the admin objects.
--   NOLOGIN: nobody logs in as the notary; the trigger runs "in its name".
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'audit_owner') THEN
    CREATE ROLE audit_owner NOLOGIN;
  END IF;
END $$;

-- --- Memberships: data operators create objects under the umbrella of data_owner ---
-- INHERIT FALSE: being a member does NOT give the owner's privileges implicitly. With inheritance
--   (the default), Postgres treats the member as OWNER of data_owner's tables, and the
--   owner skips RLS: data_engineer saw every row even when the policy allowed one.
-- SET TRUE: keeps `SET ROLE data_owner` to create objects and write the medallion on purpose
--   (from the app: session.set_local_role). What each one reads is granted explicitly in 03_grants.
-- Idempotent: granting again with other options updates the existing membership (PG16+).
GRANT data_owner TO data_engineer WITH INHERIT FALSE, SET TRUE;
GRANT data_owner TO data_analyst  WITH INHERIT FALSE, SET TRUE;

-- =============================================================================
-- Password provisioning — AT DEPLOY, not here. Example (from Docker secret / vault):
--   ALTER ROLE app_user  PASSWORD '...';
--   ALTER ROLE app_owner PASSWORD '...';
--   -- (data_engineer, data_analyst, read_external, read_internal, as needed)
-- The break-glass roles (db_admin, data_owner) and audit_owner (NOLOGIN) stay sealed by default.
-- =============================================================================

-- =============================================================================
-- 02_create_schemas.sql — Schemas (idempotent)
-- =============================================================================
-- ACTIVE baseline: app (OLTP), admin (governance), gold (analytical consumption).
-- Refinement medallion (bronze/silver): COMMENTED OUT, uncomment when you build the pipeline.
-- Each schema is owned by the owner of its domain (AUTHORIZATION).
-- Do not use `public` for the app's tables (its permissions are revoked in 03_grants).
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS app   AUTHORIZATION app_owner;    -- operational (OLTP); alembic_version also lives here
CREATE SCHEMA IF NOT EXISTS admin AUTHORIZATION audit_owner;  -- governance / audit (strictest zone)
CREATE SCHEMA IF NOT EXISTS gold  AUTHORIZATION data_owner;   -- analytical products (consumption surface)

-- --- Refinement medallion (uncomment when the pipeline is built) ---
-- CREATE SCHEMA IF NOT EXISTS bronze AUTHORIZATION data_owner;  -- raw (copy of app + external ingestion)
-- CREATE SCHEMA IF NOT EXISTS silver AUTHORIZATION data_owner;  -- clean / conformed

-- =============================================================================
-- 00_create_extensions.sql — PostgreSQL extensions (idempotent)
-- =============================================================================
-- Run as superuser/bootstrap (db_admin). Idempotent: CREATE EXTENSION IF NOT EXISTS.
--
-- ⚠️ IMAGE / SERVER PREREQUISITES (important):
--   * pgcrypto ............ ships in the standard Postgres image (contrib). Direct.
--   * pg_stat_statements .. in contrib, BUT requires shared_preload_libraries.
--   * pgaudit ............. NOT in the standard image -> install the package
--                           postgresql-18-pgaudit in the `db` service image, and preload.
--   * pg_cron ............. NOT in the standard image -> install the package
--                           postgresql-18-cron, and preload.
--   In postgresql.conf (Dockerfile/compose of the db service):
--       shared_preload_libraries = 'pg_stat_statements,pgaudit,pg_cron'
--     + restart the server.  (Infra task: see PENDING / OPS layer.)
--
-- UUID NOTE: uuid-ossp is NOT installed. Native in PG18: gen_random_uuid() (v4) and uuidv7() (v7,
--   sortable by time: a good PK). DETERMINISTIC identity (v5, same value -> same id) is NOT
--   native: uuid_generate_v5 only exists with uuid-ossp. Recommended: generate it in the app
--   (Python: uuid.uuid5(namespace, value)) so that determinism lives in a single place.
-- =============================================================================

-- --- Baseline (always active) ---
CREATE EXTENSION IF NOT EXISTS pgcrypto;             -- hashing / encryption (PII hash, etc.)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;   -- query observability (requires preload)
CREATE EXTENSION IF NOT EXISTS pgaudit;              -- statement audit -> server log (package + preload)
CREATE EXTENSION IF NOT EXISTS pg_cron;              -- scheduler inside the DB (package + preload)

-- --- Optional menu (uncomment according to the project) ---
-- CREATE EXTENSION IF NOT EXISTS ltree;             -- hierarchical tenant tree (multi-tenancy)
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;           -- fuzzy search / speed up LIKE
-- CREATE EXTENSION IF NOT EXISTS pg_partman;        -- automatic partition maintenance
-- CREATE EXTENSION IF NOT EXISTS postgres_fdw;      -- bridge between databases (Level 2)
-- CREATE EXTENSION IF NOT EXISTS pg_graphql;        -- native GraphQL (DBaaB, internal reads)
-- TimescaleDB: it is NOT a simple CREATE EXTENSION here -> it needs the timescale image
--   (see the commented `timescaledb` service in docker-compose.yml: pinned tag, preload and license).
--   The image creates it in `public`: grant USAGE on public to whoever creates hypertables (03_grants).

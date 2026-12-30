# =============================================================================
# Image of the `db` service — PostgreSQL 18 + governance extensions
# -----------------------------------------------------------------------------
# The official Postgres image does NOT include pgaudit or pg_cron. This template
# needs them for governance (see docs/architecture/db-governance.md and
# src/database/admin/00_create_extensions.sql), so they are installed here.
#
# Note: installing the package only makes the extension available; you must also:
#   1) preload it with shared_preload_libraries (done in docker-compose.yml → command),
#   2) activate it with CREATE EXTENSION (done by 00_create_extensions.sql).
# =============================================================================
FROM postgres:18.4-bookworm

# pgaudit  → session/object-level auditing.
# pg_cron  → task scheduler inside Postgres (maintenance, partitions).
# (pg_stat_statements already comes in the image; it only needs preloading.)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        postgresql-18-pgaudit \
        postgresql-18-cron \
    && rm -rf /var/lib/apt/lists/*

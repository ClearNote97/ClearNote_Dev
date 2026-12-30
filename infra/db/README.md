# infra/db — Image of the `db` service

Custom **PostgreSQL 18** image that extends the official one to include the governance
extensions that do not come built in: **pgaudit** and **pg_cron** (`pg_stat_statements` is already included).

## Why it exists

`src/database/admin/00_create_extensions.sql` runs `CREATE EXTENSION pgaudit` and `pg_cron`. That fails
on the official image for two reasons, which this piece solves in two different places:

| Requirement | Where it is solved |
|---|---|
| The extension package must be installed | **Here** (`Dockerfile`: `postgresql-18-pgaudit`, `postgresql-18-cron`). |
| It must be preloaded before accepting connections (`shared_preload_libraries`) | `docker-compose.yml` → `db.command`. |
| It must be activated in the DB (`CREATE EXTENSION`) | `src/database/admin/00_create_extensions.sql`. |

## How to use it

The `db` service in `docker-compose.yml` builds it (`build: { context: ./infra/db }`). You do not have to
run anything by hand: `docker compose up` builds it the first time.

> To change the Postgres version, edit the `FROM` here **and** the `postgresql-NN-*` package.
> With TimescaleDB this image is not used: its own already ships both extensions. Steps in `docker-compose.yml`.

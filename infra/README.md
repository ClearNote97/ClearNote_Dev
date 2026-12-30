# infra/ — Install and publish

What is not application code but is needed to run it, deliver it or deploy it: custom
images, configuration of the `docker-compose` services, and packaging.

| Folder | Role |
|---|---|
| `db/` | Custom PostgreSQL 18 image with the governance extensions (pgaudit, pg_cron). |
| `nginx/` | Reverse proxy configuration, optional. |
| `packaging/` | Distribute the product: package, executable, installer and release notes. |
| `deploy/` | Deployment to a server: production compose, proxy, deploy and rollback scripts. |

> The `docker-compose.yml` (root) references these pieces for **development**. What changes when you take the
> app to a server lives in `deploy/`.

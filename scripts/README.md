# scripts/ — Operation scripts

Operational utilities of the project (startup and maintenance tasks). Service configuration goes in `infra/`.

- `bootstrap-env.sh` — leaves `.env` and the DB secret ready **before the first `up`** (names derived from the
  folder). Called by the devcontainer `initializeCommand` and by `init.sh`. Idempotent.
- `smoke-test.sh` — is the project healthy? Folder↔`APP_NAME`, syntax, DB guards, bootstrap and the
  compose switch. No network, changes nothing. `init.sh` runs it at the end; by hand: `bash scripts/smoke-test.sh`.

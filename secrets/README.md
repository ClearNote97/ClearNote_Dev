# secrets/ — Development secrets (NOT versioned)

Secret files for **local development**, mounted as *Docker secrets* (`*_FILE`).
Their **content is in `.gitignore`**: it is never committed. In production, the orchestrator injects
the secrets; they do not come from here.

- `db_password.txt` — DB password (dev).
- `app_secret_key.txt` — app secret key (dev).
- `ai_api_key.txt` — AI API key (dev, optional).
- `mlflow_password.txt` — MLflow account in the DB (optional; created in `src/analytics/tracking/README.md`).

## Convention (it revolves around `APP_ENV`)

Each secret is resolved in a single place (`src/database/connection.py`, helper `secret_path`), derived from `APP_ENV`:

| Secret | dev (`./secrets/…`) | prod (`/run/secrets/…`) | Override |
|---|---|---|---|
| DB | `db_password.txt` | `db_password` | `DB_PASSWORD_FILE` |
| App | `app_secret_key.txt` | `app_secret_key` | `SECRET_KEY_FILE` |
| AI | `ai_api_key.txt` | `ai_api_key` | `AI_API_KEY_FILE` |

> Contract rule: zero credentials in the repo. Placeholders in `.env.example`, real values outside git.
> In **prod** the orchestrator/vault mounts these files in `/run/secrets/`; only the **dev** ones live here.

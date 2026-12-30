# `infra/deploy/` — deploy to a server

What you need to take the app to a real environment (testing or production). The development setup lives in the
`docker-compose.yml` at the root; what changes when you deploy goes here.

| Piece | What it is for |
|---|---|
| `docker-compose.prod.yml` | Production services: no code mounts, no debug ports, with automatic restart |
| `proxy/` | Reverse proxy configuration (TLS, domains, headers) |
| `deploy.sh` / `rollback.sh` | Deploy a pinned version and go back to the previous one |
| `CHECKLIST.md` | What is checked before and after each deployment |

**Rules:**

- **No secrets here.** The values come from the server's `.env` or its secret manager; only the
  **reference** by name goes in the repo.
- **You deploy a pinned version** (tag or commit), never "the latest".
- `APP_ENV=prod` decides where the secrets live (see `src/database/connection.py`).
- If the project is not deployed to a server (for example, a desktop app), delete this folder.

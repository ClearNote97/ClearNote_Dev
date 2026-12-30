#!/usr/bin/env bash
# =============================================================================
# bootstrap-env.sh — Leaves .env + the DB secret READY before the first `up`.
# =============================================================================
# Called by the devcontainer `initializeCommand` (host, before starting) and by
# `init.sh` (host mode). Idempotent. Requires bash + openssl.
#
# Why it exists: Postgres only honours POSTGRES_DB/USER on the FIRST init of the
# volume, and that cannot be undone without recreating it. If `.env` still has the
# DB placeholders at that first `up`, the database is born with the wrong name. This
# script sets the project names BEFORE compose starts anything.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."   # project root (scripts/ hangs from the root)

# Idempotent setter: replaces ONLY the value (keeps the inline comment) and leaves
# no trailing spaces. If the key does not exist, it adds it.
set_env() {
  local key="$1" val="$2"
  if grep -qE "^${key}=" .env; then
    sed -i -E "s|^(${key}=)[^[:space:]#]*|\1${val}|" .env
  else
    printf '%s=%s\n' "$key" "$val" >> .env
  fi
}

# APP_NAME = folder name (the ${APP_NAME} mount and the workspace never diverge).
folder="$(basename "$PWD")"
if ! [[ "$folder" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]*$ ]]; then
  echo "✋ The folder name '$folder' does not work for Docker or .env." >&2
  echo "   Rename it with letters without accents, numbers, '-', '_' or '.', without spaces, and try again." >&2
  exit 1
fi
[ -f .env ] || cp .env.example .env   # from the example if missing
set_env APP_NAME "$folder"

# DB_NAME/DB_USER: if they are still placeholders, derive a slug from the folder
# (Postgres identifiers in lowercase). It never overwrites values the user already set.
slug="$(printf '%s' "$folder" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '_' | sed -E 's/^_+|_+$//g')"
if grep -qE '^DB_NAME=db_project_name' .env; then set_env DB_NAME "${slug}_db"; fi
if grep -qE '^DB_USER=admin_project'     .env; then set_env DB_USER "${slug}_admin"; fi

# DB secret (docker-compose mounts it as a bind; it fails if the file does not exist).
mkdir -p secrets
[ -s secrets/db_password.txt ] || openssl rand -base64 24 > secrets/db_password.txt

echo "✅ bootstrap-env: .env ready (APP_NAME=$folder) and DB secret present."

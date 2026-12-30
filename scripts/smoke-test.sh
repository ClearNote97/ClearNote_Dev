#!/usr/bin/env bash
# =============================================================================
# smoke-test.sh — Is the project healthy? Fast, no network, changes nothing.
# =============================================================================
#   Usage:  bash scripts/smoke-test.sh
#
# Runs on the host or inside the devcontainer (where there is no Docker CLI, the
# compose checks are skipped). init.sh calls it at the end (non-blocking) and it is part of
# the startup ritual (docs/contract/session.md). Nothing is tied to the template name:
# everything is derived from the folder where the project lives.
#
# Output: ✅ ok · ⚠️ warning (does not fail) · ❌ failure (exit 1).
# =============================================================================
set -uo pipefail
cd "$(dirname "$0")/.."

pass=0; warn=0; fail=0
ok() { echo "  ✅ $*"; pass=$((pass + 1)); }
wa() { echo "  ⚠️  $*"; warn=$((warn + 1)); }
ko() { echo "  ❌ $*"; fail=$((fail + 1)); }
env_get() { grep -E "^$1=" "$2" 2>/dev/null | cut -d= -f2- | sed 's/#.*//' | tr -d '[:space:]'; }

PY="$(command -v python3 || command -v python || true)"
folder="$(basename "$PWD")"
in_container=false; [ -f /.dockerenv ] && in_container=true

echo "▶ smoke-test — $folder"

# --- 1. Folder ↔ APP_NAME -----------------------------------------------------
# If the folder is renamed, the mount (/workspaces/${APP_NAME}) and the workspace
# (/workspaces/<folder>) diverge and the container opens an empty folder.
echo "· Identity"
if [ -f .env ]; then
  app="$(env_get APP_NAME .env)"
  if [ "$app" = "$folder" ] || $in_container; then
    ok "APP_NAME matches the folder ($folder)"
  else
    wa "APP_NAME='$app' ≠ folder '$folder' (did you rename the folder?) → bash scripts/bootstrap-env.sh and rebuild the container"
  fi
  dbn="$(env_get DB_NAME .env)"; dbu="$(env_get DB_USER .env)"
  if [ "$dbn" = "db_project_name" ] || [ "$dbu" = "admin_project" ]; then
    wa "DB_NAME/DB_USER are still placeholders → bash scripts/bootstrap-env.sh (before the first up)"
  fi
else
  wa ".env does not exist yet → bash scripts/bootstrap-env.sh"
fi

# --- 2. Syntax ------------------------------------------------------------------
echo "· Syntax"
bad=0
for f in init.sh scripts/*.sh src/database/admin/run-admin.sh; do
  [ -f "$f" ] || continue
  bash -n "$f" 2>/dev/null || { ko "bash: $f"; bad=1; }
done
[ "$bad" = 0 ] && ok "bash scripts"

if [ -n "$PY" ]; then
  # ast.parse does not write __pycache__ (py_compile does).
  if out="$(find src -name '*.py' -print0 | xargs -0 "$PY" -I -c '
import ast, sys
for f in sys.argv[1:]:
    try:
        ast.parse(open(f, encoding="utf-8").read(), f)
    except SyntaxError as e:
        print(f"{f}:{e.lineno}: {e.msg}")
' 2>&1)" && [ -z "$out" ]; then
    ok "Python code (src/)"
  else
    ko "Python with syntax errors:"; echo "$out" | sed 's/^/       /'
  fi
else
  wa "no Python interpreter → the syntax check of src/ is skipped"
fi

# --- 3. DB guards (without importing the modules) ------------------------------
# include_object (autogenerate does not touch the medallion) and set_local_role (SET LOCAL
# ROLE, not SET ROLE). They are extracted with ast so as not to trigger migrations or a connection.
echo "· Database guards"
if [ -n "$PY" ] && [ -f src/database/migrations/env.py ] && [ -f src/database/session.py ]; then
  if out="$("$PY" -I - <<'PY' 2>&1
import __future__, ast

def load(path, names):
    tree = ast.parse(open(path, encoding="utf-8").read())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in names)
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) in names for t in n.targets))]
    ns = {}
    # The functions use `from __future__ import annotations`: compile them the same way.
    code = compile(ast.Module(body=keep, type_ignores=[]), path, "exec",
                   flags=__future__.annotations.compiler_flag, dont_inherit=True)
    exec(code, ns)
    return ns

class Obj:
    def __init__(self, schema):
        self.schema = schema

f = load("src/database/migrations/env.py", {"_include_object", "MANAGED_SCHEMAS"})["_include_object"]
assert f(Obj("app"), "t", "table", False, None) is True, "must include schema app"
assert f(Obj(None), "t", "table", False, None) is True, "must include tables without a schema"
assert f(Obj("bronze"), "t", "table", True, None) is False, "must EXCLUDE bronze (otherwise it proposes DROP)"
assert f(Obj("gold"), "c", "column", True, None) is False, "must EXCLUDE gold columns"

ns = load("src/database/session.py", {"set_local_role", "set_local_tenant"})
ns["text"] = lambda q: q
calls = []
class Sess:
    def execute(self, q):
        calls.append(q)
ns["set_local_role"](Sess(), "data_owner")
assert calls[-1] == 'SET LOCAL ROLE "data_owner"', calls[-1]
ns["set_local_role"](Sess(), 'x"y')
assert calls[-1] == 'SET LOCAL ROLE "x""y"', "the role name must be quoted"
class SessP:
    def execute(self, q, params=None):
        calls.append((q, params))
ns["set_local_tenant"](SessP(), "t-1")
q, params = calls[-1]
assert "set_config('app.current_tenant'" in q and q.rstrip(")").rstrip().endswith("true"), \
    "set_local_tenant must use set_config(..., true) (transaction only)"
assert params == {"t": "t-1"}, "the tenant goes as a parameter, not interpolated"
PY
  )"; then
    ok "include_object protects the medallion · set_local_role and set_local_tenant last only for the transaction"
  else
    ko "broken DB guard:"; echo "$out" | tail -1 | sed 's/^/       /'
  fi
else
  wa "no DB layer or no Python → the guards are skipped"
fi

# Governance in the SQL (active lines only, not the commented examples):
#   * data_owner membership WITHOUT inheritance (otherwise the member is "owner" and skips RLS);
#   * every table with ENABLE ROW LEVEL SECURITY also has FORCE;
#   * every view in api/gold has security_invoker (otherwise it queries as its owner).
if [ -n "$PY" ] && [ -d src/database/admin ]; then
  if out="$("$PY" -I - <<'PY' 2>&1
import glob, re
files = sorted(glob.glob("src/database/admin/*.sql") + glob.glob("src/database/migrations/versions/*.py"))
probs = []
for f in files:
    lines = open(f, encoding="utf-8").read().splitlines()
    code = "\n".join(l.split("--")[0] for l in lines if not l.lstrip().startswith(("--", "#")))
    for m in re.finditer(r"GRANT\s+data_owner\s+TO\s+[^;]+;", code, re.I):
        if not re.search(r"INHERIT\s+FALSE", m.group(0), re.I):
            probs.append(f"{f}: data_owner membership with inheritance → {' '.join(m.group(0).split())}")
    table = r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?(?:ONLY\s+)?([\w.\"]+)\s+"
    enabled = {t.lower() for t in re.findall(table + r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", code, re.I)}
    forced = {t.lower() for t in re.findall(table + r"FORCE\s+ROW\s+LEVEL\s+SECURITY", code, re.I)}
    probs += [f"{f}: {t} enables RLS without FORCE" for t in sorted(enabled - forced)]
    for m in re.finditer(r"CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+\"?(?:api|gold)\"?\.[^;]*?\bAS\b", code, re.I | re.S):
        if not re.search(r"security_invoker\s*=\s*(true|on)", m.group(0), re.I):
            probs.append(f"{f}: view without security_invoker → {' '.join(m.group(0).split())[:70]}")
print("\n".join(probs))
PY
  )" && [ -z "$out" ]; then
    ok "governance SQL: memberships without inheritance · RLS with FORCE · security_invoker views"
  else
    ko "broken governance rule:"; echo "$out" | sed 's/^/       /'
  fi
fi

# --- 4. bootstrap-env in a temporary folder ---------------------------------
echo "· Bootstrap"
if command -v openssl >/dev/null 2>&1 && [ -f scripts/bootstrap-env.sh ] && [ -f .env.example ]; then
  tmp="$(mktemp -d)"; proj="$tmp/Smoke_Project"
  mkdir -p "$proj/scripts"
  cp scripts/bootstrap-env.sh "$proj/scripts/"; cp .env.example "$proj/"
  if (cd "$proj" && bash scripts/bootstrap-env.sh >/dev/null 2>&1) \
     && [ "$(env_get APP_NAME "$proj/.env")" = "Smoke_Project" ] \
     && [ "$(env_get DB_NAME "$proj/.env")" = "smoke_project_db" ] \
     && [ "$(env_get DB_USER "$proj/.env")" = "smoke_project_admin" ] \
     && [ -s "$proj/secrets/db_password.txt" ] \
     && ! grep -qE '^(APP_NAME|DB_NAME|DB_USER)=.*[[:space:]]$' "$proj/.env"; then
    ok "bootstrap-env derives names from the folder and generates the secret"
  else
    ko "bootstrap-env did not leave .env/secret as expected"
  fi
  rm -rf "$tmp"
else
  wa "no openssl or no bootstrap-env.sh → skipped"
fi

# --- 5. compose: the DB switch (COMPOSE_PROFILES) -----------------------------
echo "· Compose"
if ! $in_container && command -v docker >/dev/null 2>&1 && [ -f docker-compose.yml ]; then
  tmp="$(mktemp -d)"
  sed 's/^COMPOSE_PROFILES=.*/COMPOSE_PROFILES=/'   .env.example > "$tmp/off.env"
  sed 's/^COMPOSE_PROFILES=.*/COMPOSE_PROFILES=db/' .env.example > "$tmp/on.env"
  off="$(env -u COMPOSE_PROFILES docker compose --env-file "$tmp/off.env" config --services 2>/dev/null | tr '\n' ' ')"
  on="$(env -u COMPOSE_PROFILES docker compose --env-file "$tmp/on.env"  config --services 2>/dev/null | tr '\n' ' ')"
  sed -i 's/^DB_HOST_PORT=[0-9]*/DB_HOST_PORT=55439/' "$tmp/on.env"
  net="$(env -u COMPOSE_PROFILES -u DB_HOST_PORT -u DB_PORT docker compose --env-file "$tmp/on.env" config 2>/dev/null)"
  rm -rf "$tmp"
  if grep -q 'host_ip: 127.0.0.1' <<<"$net" && grep -q 'published: "55439"' <<<"$net" && grep -q 'target: 5432' <<<"$net"; then
    ok "the DB is published only on 127.0.0.1 and DB_HOST_PORT does not change the internal port"
  else
    ko "DB ports: expected 127.0.0.1:\${DB_HOST_PORT}:5432"
  fi
  if [[ " $off " == *" app-dev "* && " $off " != *" db "* ]]; then ok "without DB: only app-dev"; else ko "without DB: unexpected services [$off]"; fi
  if [[ " $on " == *" db "* && " $on " == *" app-dev "* ]]; then ok "with DB: db + app-dev"; else ko "with DB: unexpected services [$on]"; fi
else
  wa "no Docker CLI (e.g. inside the container) → compose is skipped"
fi

# --- Summary ----------------------------------------------------------------
echo "▶ $pass ok · $warn warnings · $fail failures"
[ "$fail" -eq 0 ]

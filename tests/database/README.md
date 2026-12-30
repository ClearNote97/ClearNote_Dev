# tests/database — Tests of models, repositories, migrations and governance. Mirrors `src/database/`.

## Governance, tested with data

- `test_rls_isolation.py` — who sees which rows. · `test_audit.py` and `test_audit_details.py` — what gets recorded and that
  it cannot be deleted. · `test_tenant_module.py` — the tenants example of `04_rls_policies.sql`.
- `test_connection.py` — where each secret comes from, and that nothing works as superuser.
- `conftest.py` — the connection and the transaction that is rolled back. · `rls_helpers.py` — shared helpers.

It checks against a real PostgreSQL that the wall built by `src/database/admin/` holds: memberships without
inheritance, `FORCE ROW LEVEL SECURITY`, views with `security_invoker`, append-only audit and a tenant
set only per transaction. Each test runs in a transaction that is rolled back: it leaves no trace.

The **canary** tests remove the wall on purpose (inheritance, no `FORCE`, a normal view, a session-level tenant) and
check that the leak shows up. If a canary stops seeing the leak, the test is no longer proving anything.

```bash
# Inside the container, with governance applied (init.sh). The URL comes from connection.py, which
# escapes the password (the generated one often has / and +, which break a hand-written URL):
TEST_DATABASE_URL="$(uv run python -c 'from src.database.connection import database_url_string as u; print(u())')" \
  uv run pytest tests/database -v
```

Without `TEST_DATABASE_URL` they are skipped. The quick checks of the same rules, with no
database, are in `scripts/smoke-test.sh` ("Database guards").

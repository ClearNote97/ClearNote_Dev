"""Shared helpers of the governance tests: run SQL, take on a role and create a table."""

from __future__ import annotations

import uuid

import sqlalchemy as sa

T1, T2 = str(uuid.uuid4()), str(uuid.uuid4())


def run(c: sa.Connection, sql: str, **params):
    return c.execute(sa.text(sql), params)


def run_as(c: sa.Connection, role: str, sql: str, tenant: str | None = None):
    """Runs `sql` as `role` (with `tenant` as context) and goes back to the superuser.

    If `sql` fails there is no RESET: the transaction is left aborted and the savepoint that
    wraps it also undoes the SET LOCAL ROLE.
    """
    run(c, f'SET LOCAL ROLE "{role}"')
    run(c, "SELECT set_config('app.current_tenant', :t, true)", t=tenant or "")
    value = run(c, sql).scalar()
    run(c, "RESET ROLE")
    return value


def create_probe_table(c: sa.Connection, force: bool = True) -> None:
    """gold.zz_probe with one row per tenant and a read policy per tenant."""
    run(c, 'SET LOCAL ROLE "data_owner"')
    run(c, "CREATE TABLE gold.zz_probe (tenant_id uuid NOT NULL, v int)")
    run(c, "INSERT INTO gold.zz_probe VALUES (:a, 1), (:b, 2)", a=T1, b=T2)
    run(c, "ALTER TABLE gold.zz_probe ENABLE ROW LEVEL SECURITY")
    if force:
        run(c, "ALTER TABLE gold.zz_probe FORCE ROW LEVEL SECURITY")
    run(
        c,
        "CREATE POLICY zz_probe_tenant ON gold.zz_probe FOR SELECT "
        "USING (tenant_id = admin.current_tenant())",
    )
    run(c, "RESET ROLE")

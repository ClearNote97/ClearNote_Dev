"""Piezas comunes de las pruebas de gobernanza: ejecutar SQL, asumir un rol y crear una tabla."""

from __future__ import annotations

import uuid

import sqlalchemy as sa

T1, T2 = str(uuid.uuid4()), str(uuid.uuid4())


def run(c: sa.Connection, sql: str, **params):
    return c.execute(sa.text(sql), params)


def como(c: sa.Connection, rol: str, sql: str, tenant: str | None = None):
    """Ejecuta `sql` como `rol` (y con `tenant` de contexto) y vuelve al superusuario.

    Si `sql` falla, no hay RESET: la transacción quedó abortada y el savepoint que la
    envuelve deshace también el SET LOCAL ROLE.
    """
    run(c, f'SET LOCAL ROLE "{rol}"')
    run(c, "SELECT set_config('app.current_tenant', :t, true)", t=tenant or "")
    valor = run(c, sql).scalar()
    run(c, "RESET ROLE")
    return valor


def tabla_de_prueba(c: sa.Connection, force: bool = True) -> None:
    """gold.zz_probe con una fila por tenant y política de lectura por tenant."""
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

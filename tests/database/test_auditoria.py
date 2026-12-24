"""La auditoría registra lo que escribe el runtime y es append-only.

`governance_registry` solo admite cerrar una versión, y una sola vez.
"""

import pytest
import sqlalchemy as sa
from ayudas_rls import T1, como, run


def test_auditoria_registra_la_escritura_del_runtime(c):
    """Camino completo: el dueño enchufa el audit y app_user escribe con su tenant."""
    run(c, 'SET LOCAL ROLE "app_owner"')
    run(c, "CREATE TABLE app.zz_auditada (tenant_id uuid, v int)")
    run(c, "SELECT admin.enable_audit('app.zz_auditada')")
    run(c, "RESET ROLE")
    como(c, "app_user", f"INSERT INTO app.zz_auditada VALUES ('{T1}', 1) RETURNING 1", T1)
    fila = run(
        c, "SELECT operation, tenant_id::text FROM admin.audit_log WHERE table_name = 'zz_auditada'"
    ).one()
    assert tuple(fila) == ("INSERT", T1)


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE admin.audit_log SET operation = 'X' WHERE audit_id = :id",
        "DELETE FROM admin.audit_log WHERE audit_id = :id",
        "TRUNCATE admin.audit_log",
        "TRUNCATE admin.audit_log_default",
    ],
)
def test_audit_log_es_append_only(c, sql):
    nuevo = run(
        c, "INSERT INTO admin.audit_log (operation) VALUES ('INSERT') RETURNING audit_id"
    ).scalar()
    with pytest.raises(sa.exc.DBAPIError, match="append-only"), c.begin_nested():
        run(c, sql, id=nuevo)


def test_governance_registry_solo_cierra_una_vez(c):
    rid = run(
        c,
        "INSERT INTO admin.governance_registry (command_tag) VALUES ('PRUEBA') "
        "RETURNING registry_id",
    ).scalar()
    run(
        c,
        "UPDATE admin.governance_registry SET superseded_at = now(), valid_to = now() "
        "WHERE registry_id = :i",
        i=rid,
    )
    for sql in (
        "UPDATE admin.governance_registry SET superseded_at = now() WHERE registry_id = :i",
        "UPDATE admin.governance_registry SET command_tag = 'OTRO' WHERE registry_id = :i",
        "DELETE FROM admin.governance_registry WHERE registry_id = :i",
    ):
        with pytest.raises(sa.exc.DBAPIError, match="cerrar una versión"), c.begin_nested():
            run(c, sql, i=rid)

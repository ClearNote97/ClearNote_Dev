"""Aislamiento de la gobernanza contra un PostgreSQL real.

Comprueba, con datos, lo que el SQL de `src/database/admin/` promete:

* los miembros de `data_owner` NO heredan sus privilegios (si heredan, se saltan el RLS);
* con FORCE, ni quien actúa como dueño ve filas fuera de su política, y el dueño solo
  escribe si tiene una política explícita;
* una vista expuesta con `security_invoker` respeta el RLS del lector;
* la auditoría es append-only (y `governance_registry` solo admite cerrar una versión);
* el tenant fijado con `set_config(..., true)` muere con la transacción.

Cada prueba corre dentro de una transacción que se deshace al final: no deja rastro.
Los *canary* quitan el muro a propósito y verifican que la prueba lo detecta (un chequeo
que nunca falla no prueba nada).

Requiere una base con la gobernanza aplicada (init.sh o run-admin.sh) y una URL de
SUPERUSUARIO (para asumir los roles con SET ROLE):

    TEST_DATABASE_URL=postgresql+psycopg2://<usuario>:<clave>@db:5432/<base> pytest tests/database

Sin TEST_DATABASE_URL, el módulo se omite.
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator

import pytest

URL = os.getenv("TEST_DATABASE_URL")
if not URL:
    pytest.skip("TEST_DATABASE_URL no definida: se omiten las pruebas contra Postgres",
                allow_module_level=True)

import sqlalchemy as sa  # noqa: E402  (solo si hay base contra la cual probar)

T1, T2 = str(uuid.uuid4()), str(uuid.uuid4())


@pytest.fixture(scope="module")
def engine() -> Iterator[sa.Engine]:
    eng = sa.create_engine(URL)
    with eng.connect() as c:
        faltan = c.execute(sa.text(
            "SELECT array_agg(s) FROM unnest(ARRAY['admin','gold']) s "
            "WHERE NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = s)")).scalar()
        if faltan:
            pytest.skip(f"falta la gobernanza en la base (schemas {faltan}): corre init.sh o run-admin.sh")
    yield eng
    eng.dispose()


@pytest.fixture()
def c(engine: sa.Engine) -> Iterator[sa.Connection]:
    """Conexión dentro de una transacción que SIEMPRE se deshace."""
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            yield conn
        finally:
            trans.rollback()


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
    run(c, "CREATE POLICY zz_probe_tenant ON gold.zz_probe FOR SELECT "
           "USING (tenant_id = admin.current_tenant())")
    run(c, "RESET ROLE")


# --- R1: membresías sin herencia -------------------------------------------------

def test_miembros_de_data_owner_no_heredan(c):
    filas = run(c, """
        SELECT m.rolname, a.inherit_option, a.set_option
          FROM pg_auth_members a
          JOIN pg_roles r ON r.oid = a.roleid
          JOIN pg_roles m ON m.oid = a.member
         WHERE r.rolname = 'data_owner'""").all()
    miembros = {f.rolname: (f.inherit_option, f.set_option) for f in filas}
    for rol in ("data_engineer", "data_analyst"):
        assert miembros.get(rol) == (False, True), f"{rol}: membresía {miembros.get(rol)} (esperado sin herencia, con SET)"


def test_equipo_de_datos_ve_solo_su_tenant(c):
    tabla_de_prueba(c)
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 1
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe") == 0, "sin contexto debe fallar cerrado"


def test_canary_herencia_y_sin_force_filtra_todo(c):
    """Con la membresía vieja (herencia) y sin FORCE, el miembro es 'dueño' y lo ve todo."""
    tabla_de_prueba(c, force=False)
    run(c, "GRANT data_owner TO data_engineer WITH INHERIT TRUE")   # se deshace con la transacción
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 2


def test_force_aplica_aun_actuando_como_dueno(c):
    tabla_de_prueba(c)
    assert como(c, "data_owner", "SELECT count(*) FROM gold.zz_probe", T1) == 1


def test_dueno_escribe_solo_con_politica_explicita(c):
    tabla_de_prueba(c)
    with pytest.raises(sa.exc.DBAPIError, match="row-level security"), c.begin_nested():
        como(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1)
    run(c, "CREATE POLICY zz_probe_owner ON gold.zz_probe TO data_owner USING (true) WITH CHECK (true)")
    assert como(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1) == 1


# --- R2: vistas expuestas ------------------------------------------------------

def _vistas(c):
    run(c, 'SET LOCAL ROLE "data_owner"')
    run(c, "CREATE VIEW gold.zz_v_normal AS SELECT * FROM gold.zz_probe")
    run(c, "CREATE VIEW gold.zz_v_invoker WITH (security_invoker = true) AS SELECT * FROM gold.zz_probe")
    run(c, "RESET ROLE")


def test_vista_security_invoker_respeta_el_rls_del_lector(c):
    tabla_de_prueba(c)
    _vistas(c)
    assert como(c, "read_external", "SELECT count(*) FROM gold.zz_v_invoker", T1) == 1


def test_canary_vista_normal_sin_force_filtra_todo(c):
    tabla_de_prueba(c, force=False)
    _vistas(c)
    assert como(c, "read_external", "SELECT count(*) FROM gold.zz_v_normal", T1) == 2
    assert como(c, "read_external", "SELECT count(*) FROM gold.zz_v_invoker", T1) == 1


# --- R3: auditoría append-only -----------------------------------------------

def test_auditoria_registra_la_escritura_del_runtime(c):
    """Camino completo: el dueño enchufa el audit y app_user escribe con su tenant."""
    run(c, 'SET LOCAL ROLE "app_owner"')
    run(c, "CREATE TABLE app.zz_auditada (tenant_id uuid, v int)")
    run(c, "SELECT admin.enable_audit('app.zz_auditada')")
    run(c, "RESET ROLE")
    como(c, "app_user", f"INSERT INTO app.zz_auditada VALUES ('{T1}', 1) RETURNING 1", T1)
    fila = run(c, "SELECT operation, tenant_id::text FROM admin.audit_log "
                  "WHERE table_name = 'zz_auditada'").one()
    assert tuple(fila) == ("INSERT", T1)


@pytest.mark.parametrize("sql", [
    "UPDATE admin.audit_log SET operation = 'X' WHERE audit_id = :id",
    "DELETE FROM admin.audit_log WHERE audit_id = :id",
    "TRUNCATE admin.audit_log",
    "TRUNCATE admin.audit_log_default",
])
def test_audit_log_es_append_only(c, sql):
    nuevo = run(c, "INSERT INTO admin.audit_log (operation) VALUES ('INSERT') RETURNING audit_id").scalar()
    with pytest.raises(sa.exc.DBAPIError, match="append-only"), c.begin_nested():
        run(c, sql, id=nuevo)


def test_governance_registry_solo_cierra_una_vez(c):
    rid = run(c, "INSERT INTO admin.governance_registry (command_tag) VALUES ('PRUEBA') "
                 "RETURNING registry_id").scalar()
    run(c, "UPDATE admin.governance_registry SET superseded_at = now(), valid_to = now() "
           "WHERE registry_id = :i", i=rid)
    for sql in ("UPDATE admin.governance_registry SET superseded_at = now() WHERE registry_id = :i",
                "UPDATE admin.governance_registry SET command_tag = 'OTRO' WHERE registry_id = :i",
                "DELETE FROM admin.governance_registry WHERE registry_id = :i"):
        with pytest.raises(sa.exc.DBAPIError, match="cerrar una versión"), c.begin_nested():
            run(c, sql, i=rid)


# --- R4: el tenant dura solo la transacción --------------------------------------

def test_tenant_local_muere_con_la_transaccion(engine):
    with engine.connect() as c:
        with c.begin():
            run(c, "SELECT set_config('app.current_tenant', :t, true)", t=T1)
        assert run(c, "SELECT admin.current_tenant()").scalar() is None


def test_canary_tenant_de_sesion_queda_pegado(engine):
    with engine.connect() as c:
        with c.begin():
            run(c, "SELECT set_config('app.current_tenant', :t, false)", t=T1)
        try:
            assert str(run(c, "SELECT admin.current_tenant()").scalar()) == T1
        finally:
            run(c, "RESET app.current_tenant")
            c.commit()

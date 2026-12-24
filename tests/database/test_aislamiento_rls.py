"""Aislamiento de la gobernanza contra un PostgreSQL real.

Comprueba, con datos, lo que el SQL de `src/database/admin/` promete:

* los miembros de `data_owner` NO heredan sus privilegios (si heredan, se saltan el RLS);
* con FORCE, ni quien actúa como dueño ve filas fuera de su política, y el dueño solo
  escribe si tiene una política explícita;
* una vista expuesta con `security_invoker` respeta el RLS del lector;
* el tenant fijado con `set_config(..., true)` muere con la transacción.

Cada prueba corre dentro de una transacción que se deshace al final: no deja rastro.
Los *canary* quitan el muro a propósito y verifican que la prueba lo detecta (un chequeo
que nunca falla no prueba nada).
"""

import pytest
import sqlalchemy as sa
from ayudas_rls import T1, como, run, tabla_de_prueba

# --- R1: membresías sin herencia -------------------------------------------------


def test_miembros_de_data_owner_no_heredan(c):
    filas = run(
        c,
        """
        SELECT m.rolname, a.inherit_option, a.set_option
          FROM pg_auth_members a
          JOIN pg_roles r ON r.oid = a.roleid
          JOIN pg_roles m ON m.oid = a.member
         WHERE r.rolname = 'data_owner'""",
    ).all()
    miembros = {f.rolname: (f.inherit_option, f.set_option) for f in filas}
    for rol in ("data_engineer", "data_analyst"):
        assert miembros.get(rol) == (False, True), (
            f"{rol}: membresía {miembros.get(rol)} (esperado sin herencia, con SET)"
        )


def test_equipo_de_datos_ve_solo_su_tenant(c):
    tabla_de_prueba(c)
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 1
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe") == 0, (
        "sin contexto debe fallar cerrado"
    )


def test_canary_herencia_y_sin_force_filtra_todo(c):
    """Con la membresía vieja (herencia) y sin FORCE, el miembro es 'dueño' y lo ve todo."""
    tabla_de_prueba(c, force=False)
    run(c, "GRANT data_owner TO data_engineer WITH INHERIT TRUE")  # se deshace con la transacción
    assert como(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 2


def test_force_aplica_aun_actuando_como_dueno(c):
    tabla_de_prueba(c)
    assert como(c, "data_owner", "SELECT count(*) FROM gold.zz_probe", T1) == 1


def test_dueno_escribe_solo_con_politica_explicita(c):
    tabla_de_prueba(c)
    with pytest.raises(sa.exc.DBAPIError, match="row-level security"), c.begin_nested():
        como(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1)
    run(
        c,
        "CREATE POLICY zz_probe_owner ON gold.zz_probe TO data_owner USING (true) WITH CHECK (true)",
    )
    assert (
        como(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1) == 1
    )


# --- R2: vistas expuestas ------------------------------------------------------


def _vistas(c):
    run(c, 'SET LOCAL ROLE "data_owner"')
    run(c, "CREATE VIEW gold.zz_v_normal AS SELECT * FROM gold.zz_probe")
    run(
        c,
        "CREATE VIEW gold.zz_v_invoker WITH (security_invoker = true) AS SELECT * FROM gold.zz_probe",
    )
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

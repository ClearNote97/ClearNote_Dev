"""Governance isolation against a real PostgreSQL.

Checks, with data, what the SQL in `src/database/admin/` promises:

* members of `data_owner` do NOT inherit its privileges (if they do, they skip RLS);
* with FORCE, not even someone acting as owner sees rows outside its policy, and the owner only
  writes if it has an explicit policy;
* a view exposed with `security_invoker` respects the reader's RLS;
* the tenant set with `set_config(..., true)` dies with the transaction.

Each test runs inside a transaction that is rolled back at the end: it leaves no trace.
The *canary* tests remove the wall on purpose and check that the test detects it (a check
that never fails proves nothing).
"""

import pytest
import sqlalchemy as sa
from rls_helpers import T1, create_probe_table, run, run_as

# --- R1: memberships without inheritance -----------------------------------------


def test_data_owner_members_do_not_inherit(c):
    rows = run(
        c,
        """
        SELECT m.rolname, a.inherit_option, a.set_option
          FROM pg_auth_members a
          JOIN pg_roles r ON r.oid = a.roleid
          JOIN pg_roles m ON m.oid = a.member
         WHERE r.rolname = 'data_owner'""",
    ).all()
    members = {r.rolname: (r.inherit_option, r.set_option) for r in rows}
    for role in ("data_engineer", "data_analyst"):
        assert members.get(role) == (False, True), (
            f"{role}: membership {members.get(role)} (expected no inheritance, with SET)"
        )


def test_data_team_sees_only_its_tenant(c):
    create_probe_table(c)
    assert run_as(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 1
    assert run_as(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe") == 0, (
        "without context it must fail closed"
    )


def test_canary_inheritance_without_force_leaks_everything(c):
    """With the old membership (inheritance) and no FORCE, the member is 'owner' and sees all."""
    create_probe_table(c, force=False)
    run(c, "GRANT data_owner TO data_engineer WITH INHERIT TRUE")  # undone with the transaction
    assert run_as(c, "data_engineer", "SELECT count(*) FROM gold.zz_probe", T1) == 2


def test_force_applies_even_when_acting_as_owner(c):
    create_probe_table(c)
    assert run_as(c, "data_owner", "SELECT count(*) FROM gold.zz_probe", T1) == 1


def test_owner_writes_only_with_explicit_policy(c):
    create_probe_table(c)
    with pytest.raises(sa.exc.DBAPIError, match="row-level security"), c.begin_nested():
        run_as(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1)
    run(
        c,
        "CREATE POLICY zz_probe_owner ON gold.zz_probe TO data_owner USING (true) WITH CHECK (true)",
    )
    assert (
        run_as(c, "data_owner", f"INSERT INTO gold.zz_probe VALUES ('{T1}', 3) RETURNING 1", T1)
        == 1
    )


# --- R2: exposed views ---------------------------------------------------------


def _create_views(c):
    run(c, 'SET LOCAL ROLE "data_owner"')
    run(c, "CREATE VIEW gold.zz_v_normal AS SELECT * FROM gold.zz_probe")
    run(
        c,
        "CREATE VIEW gold.zz_v_invoker WITH (security_invoker = true) AS SELECT * FROM gold.zz_probe",
    )
    run(c, "RESET ROLE")


def test_security_invoker_view_respects_the_readers_rls(c):
    create_probe_table(c)
    _create_views(c)
    assert run_as(c, "read_external", "SELECT count(*) FROM gold.zz_v_invoker", T1) == 1


def test_canary_normal_view_without_force_leaks_everything(c):
    create_probe_table(c, force=False)
    _create_views(c)
    assert run_as(c, "read_external", "SELECT count(*) FROM gold.zz_v_normal", T1) == 2
    assert run_as(c, "read_external", "SELECT count(*) FROM gold.zz_v_invoker", T1) == 1


# --- R4: the tenant lasts only for the transaction -------------------------------


def test_local_tenant_dies_with_the_transaction(engine):
    with engine.connect() as c:
        with c.begin():
            run(c, "SELECT set_config('app.current_tenant', :t, true)", t=T1)
        assert run(c, "SELECT admin.current_tenant()").scalar() is None


def test_canary_session_tenant_sticks(engine):
    with engine.connect() as c:
        with c.begin():
            run(c, "SELECT set_config('app.current_tenant', :t, false)", t=T1)
        try:
            assert str(run(c, "SELECT admin.current_tenant()").scalar()) == T1
        finally:
            run(c, "RESET app.current_tenant")
            c.commit()

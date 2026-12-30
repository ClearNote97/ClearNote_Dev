"""What the audit stores: personal data redacted, and every rule change with its state."""

import hashlib

import pytest
from rls_helpers import create_probe_table, run


@pytest.mark.parametrize(
    ("strategy", "value", "stored"),
    [
        ("mask", "123", {"id": 1, "doc": "***"}),
        ("omit", "123", {"id": 1}),
        ("hash", "123", {"id": 1, "doc": "h:" + hashlib.sha256(b"123").hexdigest()}),
        ("mask", None, {"id": 1, "doc": None}),
        ("hash", None, {"id": 1, "doc": None}),
    ],
)
def test_personal_data_is_redacted_without_losing_the_row(c, strategy, value, stored):
    run(c, 'SET LOCAL ROLE "app_owner"')
    run(c, "CREATE TABLE app.zz_people (id int, doc text)")
    run(c, "SELECT admin.enable_audit('app.zz_people')")
    run(c, "RESET ROLE")
    run(
        c,
        "INSERT INTO admin.pii_columns (schema_name, table_name, column_name, strategy) "
        "VALUES ('app', 'zz_people', 'doc', :s)",
        s=strategy,
    )
    run(c, 'SET LOCAL ROLE "app_user"')
    run(c, "INSERT INTO app.zz_people VALUES (1, :v)", v=value)
    run(c, "RESET ROLE")
    sql = "SELECT new_data FROM admin.audit_log WHERE table_name = 'zz_people'"
    assert run(c, sql).scalar() == stored


def last_change(c) -> tuple:
    sql = (
        "SELECT command_tag, object_identity, rule_snapshot FROM admin.governance_registry "
        "ORDER BY registry_id DESC LIMIT 1"
    )
    return tuple(run(c, sql).one())


def test_a_new_policy_is_recorded_with_its_rule(c):
    create_probe_table(c)
    tag, name, rule = last_change(c)
    assert (tag, name) == ("CREATE POLICY", "zz_probe_tenant on gold.zz_probe")
    assert "current_tenant" in rule["using"]


def test_turning_rls_off_is_visible_in_the_registry(c):
    create_probe_table(c)
    run(c, "ALTER TABLE gold.zz_probe DISABLE ROW LEVEL SECURITY")
    assert last_change(c) == (
        "ALTER TABLE",
        "gold.zz_probe",
        {"rls_enabled": False, "rls_forced": True},
    )


@pytest.mark.parametrize(
    "sql", ["DROP POLICY zz_probe_tenant ON gold.zz_probe", "DROP TABLE gold.zz_probe"]
)
def test_a_dropped_policy_leaves_a_trace(c, sql):
    create_probe_table(c)
    run(c, sql)
    tag, name, _ = last_change(c)
    assert (tag, name) == (" ".join(sql.split()[:2]), "zz_probe_tenant on gold.zz_probe")


def test_update_and_delete_are_audited_with_the_before(c):
    run(c, 'SET LOCAL ROLE "app_owner"')
    run(c, "CREATE TABLE app.zz_stock (v int)")
    run(c, "SELECT admin.enable_audit('app.zz_stock')")
    run(c, "INSERT INTO app.zz_stock VALUES (1)")
    run(c, "UPDATE app.zz_stock SET v = 2")
    run(c, "DELETE FROM app.zz_stock")
    run(c, "RESET ROLE")
    rows = run(
        c,
        "SELECT operation, old_data, new_data FROM admin.audit_log "
        "WHERE table_name = 'zz_stock' ORDER BY audit_id",
    ).all()
    assert [tuple(r) for r in rows] == [
        ("INSERT", None, {"v": 1}),
        ("UPDATE", {"v": 1}, {"v": 2}),
        ("DELETE", {"v": 2}, None),
    ]


def test_a_grant_is_recorded(c):
    run(c, "GRANT SELECT ON admin.job_run TO read_internal")
    assert last_change(c)[0] == "GRANT"


def test_the_pipeline_owner_can_write_its_run(c):
    run(c, 'SET LOCAL ROLE "data_owner"')
    sql = "INSERT INTO admin.job_run (job_name) VALUES ('x') RETURNING status"
    assert run(c, sql).scalar() == "running"

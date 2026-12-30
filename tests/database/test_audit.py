"""The audit records what the runtime writes and is append-only.

`governance_registry` only allows closing a version, and only once.
"""

import os

import pytest
import sqlalchemy as sa
from rls_helpers import T1, T2, run, run_as
from sqlmodel import Session


def test_audit_records_the_runtime_write(c, monkeypatch):
    """Full path: the owner plugs in the audit and app_user writes with its tenant and user."""
    run(c, 'SET LOCAL ROLE "app_owner"')
    run(c, "CREATE TABLE app.zz_audited (tenant_id uuid, v int)")
    run(c, "SELECT admin.enable_audit('app.zz_audited')")
    run(c, "RESET ROLE")
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_DATABASE_URL"])
    from src.database.session import set_local_user  # reads the connection when imported

    set_local_user(Session(bind=c), T2)
    run_as(c, "app_user", f"INSERT INTO app.zz_audited VALUES ('{T1}', 1) RETURNING 1", T1)
    row = run(
        c,
        "SELECT operation, tenant_id::text, app_user_id::text FROM admin.audit_log "
        "WHERE table_name = 'zz_audited'",
    ).one()
    assert tuple(row) == ("INSERT", T1, T2)


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE admin.audit_log SET operation = 'X' WHERE audit_id = :id",
        "DELETE FROM admin.audit_log WHERE audit_id = :id",
        "TRUNCATE admin.audit_log",
        "TRUNCATE admin.audit_log_default",
    ],
)
def test_audit_log_is_append_only(c, sql):
    new_id = run(
        c, "INSERT INTO admin.audit_log (operation) VALUES ('INSERT') RETURNING audit_id"
    ).scalar()
    with pytest.raises(sa.exc.DBAPIError, match="append-only"), c.begin_nested():
        run(c, sql, id=new_id)


def test_governance_registry_closes_only_once(c):
    rid = run(
        c,
        "INSERT INTO admin.governance_registry (command_tag) VALUES ('TEST') RETURNING registry_id",
    ).scalar()
    run(
        c,
        "UPDATE admin.governance_registry SET superseded_at = now(), valid_to = now() "
        "WHERE registry_id = :i",
        i=rid,
    )
    for sql in (
        "UPDATE admin.governance_registry SET superseded_at = now() WHERE registry_id = :i",
        "UPDATE admin.governance_registry SET command_tag = 'OTHER' WHERE registry_id = :i",
        "DELETE FROM admin.governance_registry WHERE registry_id = :i",
    ):
        with pytest.raises(sa.exc.DBAPIError, match="closing a current version"), c.begin_nested():
            run(c, sql, i=rid)

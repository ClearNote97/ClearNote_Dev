"""The multi-tenancy reference in 04_rls_policies.sql can be copied and works.

It runs the commented lines of that file as they are, so the example cannot go stale.
"""

import re
from pathlib import Path

import pytest
from rls_helpers import run, run_as

SQL_FILE = Path(__file__).parents[2] / "src/database/admin/04_rls_policies.sql"
COMPANY, BRANCH, OTHER = (f"00000000-0000-0000-0000-00000000000{n}" for n in (1, 2, 3))


def reference(first: str, last: str) -> str:
    """The commented SQL between two numbered steps, without the comment marks."""
    text = SQL_FILE.read_text(encoding="utf-8").split("MULTI-TENANCY MODULE", 1)[1]
    text = text[text.index(f"-- {first})") : text.index(f"-- {last})")]
    return "\n".join(re.findall(r"^--      (.*)$", text, re.MULTILINE)).replace(
        "<table>", "zz_sales"
    )


@pytest.fixture()
def tenants(c):
    """A company with a branch, another company, and one sale of each in app and gold."""
    c.exec_driver_sql(reference("1", "3"))
    run(
        c,
        "INSERT INTO app.tenants (id, path, name) VALUES "
        f"('{COMPANY}', 'a', 'A'), ('{BRANCH}', 'a.north', 'A north'), ('{OTHER}', 'b', 'B')",
    )
    for schema, owner in (("app", "app_owner"), ("gold", "data_owner")):
        run(c, f"SET LOCAL ROLE {owner}")
        run(c, f"CREATE TABLE {schema}.zz_sales (tenant_id uuid)")
        run(c, "RESET ROLE")
        run(c, f"INSERT INTO {schema}.zz_sales VALUES ('{COMPANY}'), ('{BRANCH}'), ('{OTHER}')")
    c.exec_driver_sql(reference("3", "4"))
    return c


@pytest.mark.parametrize(
    ("role", "table", "tenant", "rows"),
    [
        ("app_user", "app.zz_sales", COMPANY, 2),
        ("app_user", "app.zz_sales", BRANCH, 1),
        ("app_user", "app.zz_sales", None, 0),
        ("read_external", "gold.zz_sales", OTHER, 1),
        ("read_internal", "gold.zz_sales", None, 3),
        ("data_owner", "gold.zz_sales", None, 3),
    ],
)
def test_each_role_sees_its_subtree(tenants, role, table, tenant, rows):
    assert run_as(tenants, role, f"SELECT count(*) FROM {table}", tenant) == rows

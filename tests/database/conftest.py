"""Connection to a real PostgreSQL for the governance tests.

It needs a database with governance applied (init.sh or run-admin.sh) and a SUPERUSER URL
in TEST_DATABASE_URL (to take on the roles with SET ROLE). Without it, these tests are skipped.
See the command in this folder's README.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
import sqlalchemy as sa


@pytest.fixture(scope="module")
def engine() -> Iterator[sa.Engine]:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL not set: the tests against Postgres are skipped")
    eng = sa.create_engine(url)
    with eng.connect() as c:
        missing = c.execute(
            sa.text(
                "SELECT array_agg(s) FROM unnest(ARRAY['admin','gold']) s "
                "WHERE NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = s)"
            )
        ).scalar()
        if missing:
            pytest.skip(
                f"governance is missing in the database (schemas {missing}): "
                "run init.sh or run-admin.sh"
            )
    yield eng
    eng.dispose()


@pytest.fixture()
def c(engine: sa.Engine) -> Iterator[sa.Connection]:
    """Connection inside a transaction that is ALWAYS rolled back."""
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            yield conn
        finally:
            trans.rollback()

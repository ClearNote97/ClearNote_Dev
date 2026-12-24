"""Conexión a un PostgreSQL real para las pruebas de gobernanza.

Requiere una base con la gobernanza aplicada (init.sh o run-admin.sh) y una URL de SUPERUSUARIO
en TEST_DATABASE_URL (para asumir los roles con SET ROLE). Sin ella, estas pruebas se omiten.
Ver el comando en el README de esta carpeta.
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
        pytest.skip("TEST_DATABASE_URL no definida: se omiten las pruebas contra Postgres")
    eng = sa.create_engine(url)
    with eng.connect() as c:
        faltan = c.execute(
            sa.text(
                "SELECT array_agg(s) FROM unnest(ARRAY['admin','gold']) s "
                "WHERE NOT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = s)"
            )
        ).scalar()
        if faltan:
            pytest.skip(
                f"falta la gobernanza en la base (schemas {faltan}): corre init.sh o run-admin.sh"
            )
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

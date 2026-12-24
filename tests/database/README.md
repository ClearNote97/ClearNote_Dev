# tests/database — Tests de modelos, repositorios, migraciones y gobernanza. Espeja `src/database/`.

## La gobernanza, probada con datos

- `test_aislamiento_rls.py` — quién ve qué filas. · `test_auditoria.py` — qué queda registrado y que no se puede borrar.
- `conftest.py` — la conexión y la transacción que se deshace. · `ayudas_rls.py` — piezas comunes.

Verifica contra un PostgreSQL real que el muro de `src/database/admin/` aguanta: membresías sin
herencia, `FORCE ROW LEVEL SECURITY`, vistas con `security_invoker`, auditoría append-only y tenant
fijado solo por transacción. Cada prueba corre en una transacción que se deshace: no deja rastro.

Los **canary** quitan el muro a propósito (herencia, sin `FORCE`, vista normal, tenant de sesión) y
comprueban que la fuga aparece. Si un canary deja de ver la fuga, la prueba ya no está probando nada.

```bash
# Dentro del contenedor, con la gobernanza aplicada (init.sh). La URL sale de connection.py, que
# escapa la clave (la generada suele traer / y +, que a mano rompen la URL):
TEST_DATABASE_URL="$(uv run python -c 'from src.database.connection import database_url_string as u; print(u())')" \
  uv run pytest tests/database -v
```

Sin `TEST_DATABASE_URL` se omiten. Los chequeos rápidos de las mismas reglas, sin base de
datos, están en `scripts/smoke-test.sh` («Guards de la base de datos»).

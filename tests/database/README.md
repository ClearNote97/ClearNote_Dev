# tests/database — Tests de modelos, repositorios, migraciones y gobernanza. Espeja `src/database/`.

## `test_aislamiento_rls.py` — la gobernanza, probada con datos

Verifica contra un PostgreSQL real que el muro de `src/database/admin/` aguanta: membresías sin
herencia, `FORCE ROW LEVEL SECURITY`, vistas con `security_invoker`, auditoría append-only y tenant
fijado solo por transacción. Cada prueba corre en una transacción que se deshace: no deja rastro.

Los **canary** quitan el muro a propósito (herencia, sin `FORCE`, vista normal, tenant de sesión) y
comprueban que la fuga aparece. Si un canary deja de ver la fuga, la prueba ya no está probando nada.

```bash
# Con la gobernanza aplicada (init.sh) y una URL de SUPERUSUARIO (para asumir roles):
TEST_DATABASE_URL="postgresql+psycopg2://<usuario>:<clave>@db:5432/<base>" pytest tests/database -v
```

Sin `TEST_DATABASE_URL` el módulo se omite. Los chequeos rápidos de las mismas reglas, sin base de
datos, están en `scripts/smoke-test.sh` («Guards de la base de datos»).

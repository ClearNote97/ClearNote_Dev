# Plan — Feature 000 (ejemplo)

> El **CÓMO**. Debe poder leerse y ejecutarse sin adivinar. Enlaza al `spec.md`.

## Arquitectura
_¿La regla de negocio es **simple** o **complicada**, y por qué? De eso dependen las capas y las pruebas
([CB-005](../../../docs/estandar/reglas/CB-005.md))._

_Componentes tocados (frontend / backend / database / analytics) y cómo se conectan._

## Modelo de datos
- Tablas nuevas/modificadas: …
- ¿Bitemporal? ¿RLS (tenant)? ¿Auditada? → enlaza a `docs/architecture/gobernanza-db.md`.
- Migración Alembic prevista: …

## Contratos
_Endpoints / esquemas / eventos. Si es transversal, va también en `spec/contracts/`._

## Estándar
_Temas de [`docs/estandar/`](../../../docs/estandar/INICIO.md) que aplican, y las excepciones con su porqué, p. ej. «CB-010: dos hojas,
porque…»._

## Estrategia de pruebas
- Unit (espejo de `src/`): …
- Acceptance (contra el `spec.md`): `tests/acceptance/…`

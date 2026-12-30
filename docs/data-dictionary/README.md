# docs/data-dictionary — Diccionario de datos (índice maestro)

Qué significa cada **tabla y columna**, organizado **por schema** (espeja la arquitectura medallion +
gobernanza). Este archivo es el **índice**; el detalle vive en cada subcarpeta.

| Schema | Carpeta | Rol |
|---|---|---|
| `app` | [`app/`](./app/) | Datos transaccionales de la aplicación (OLTP). |
| `gold` | [`gold/`](./gold/) | Productos de analítica listos para consumo (OLAP). |
| `admin` | — | Gobernanza (audit_log, governance_registry, pii_columns). Ver `docs/architecture/`. |

> _bronze/silver_ se documentan aquí cuando se activen (hoy comentados en `admin/02_create_schemas.sql`).
> Convención por tabla: **nombre · propósito · qué es cada fila · ¿bitemporal? · ¿PII? · ¿tenant-scoped? · columnas**.

- **Qué es cada fila**, en una frase: «un producto dentro de una factura» ([CB-018](../estandar/reglas/CB-018.md)).
- **Lo que cambia con el tiempo** dice, en su columna, «se corrige» o «se conserva» ([CB-019](../estandar/reglas/CB-019.md)).
- **Cada dato personal** dice para qué se usa y cuándo se borra ([CB-024](../estandar/reglas/CB-024.md)).

## Indicadores

Van en `indicadores.md`, cuando aparezca el primero. **Cada uno se define una sola vez**, y pantallas e informes lo toman de
ahí ([CB-020](../estandar/reglas/CB-020.md)).

| Indicador | Fórmula | Qué incluye y qué no | Unidad | Se calcula en |
|---|---|---|---|---|
| _Margen_ | _ganancia total ÷ ventas totales_ | _Sin devoluciones ni impuestos_ | _%_ | _`gold.ventas_mes`_ |

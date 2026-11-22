# 🏢 Multi-tenancy jerárquico — modelo y RLS

> Cómo la plataforma **aísla los datos de cada cliente** sobre schemas compartidos, con un **árbol de tenants**
> y **una sola política de RLS por subárbol**. Doc de arquitectura (descriptivo: *cómo y por qué*).
> Las decisiones y su contexto viven en [`gobernanza-db.md`](./gobernanza-db.md).

## Idea central

Los tenants forman un **árbol**: la **plataforma** (raíz) → **clientes** → **sub-unidades/sucursales** (hijos).
La regla de visibilidad es **una sola**:

> **Cada quien ve su subárbol** (él mismo + sus descendientes).

| Quién | Posición en el árbol | Ve |
|---|---|---|
| Plataforma (los desarrolladores) | raíz | **todo** (todos son sus descendientes) |
| Cliente (Tienda A, matriz) | nodo | A + sus sucursales |
| Sucursal (A-Norte) | hoja | solo A-Norte |

El multi-tenancy **plano** es un caso particular: un árbol de 2 niveles (raíz + clientes). Por eso esta política los cubre a los dos.

## Piezas

1. **Tabla `app.tenants`** — el árbol: `id (uuid)`, `parent_id`, `path (ltree)`, `name`, `type`.
   Es **estado/referencia** → **bitemporal** (permite reconstruir "quién fue hijo de quién y cuándo").
2. **Contexto de la transacción** — la app, tras autenticar al usuario, lo fija por petición con
   `session.set_local_tenant(s, tenant_id)` (`set_config(..., true)`: dura solo la transacción). Es el **único** punto autorizado.
3. **Función `admin.subtree(tenant)`** — devuelve el tenant y todos sus descendientes (vía `ltree`, rápido e indexado con GiST).
4. **Política RLS única** (en `app` y `gold`):
   ```sql
   USING (tenant_id <@ (SELECT path FROM app.tenants
                        WHERE id = current_setting('app.current_tenant')::uuid))
   -- o equivalente: tenant_id IN (SELECT id FROM admin.subtree(current_setting('app.current_tenant')::uuid))
   ```

## Ejemplo

```
plataforma
├── tienda_a
│   ├── a_norte
│   └── a_sur
└── tienda_b
```

- **María** (sesión = `a_norte`) → ve **solo `a_norte`**.
- **Gerente de Tienda A** (sesión = `tienda_a`) → ve **`a` + `a_norte` + `a_sur`**.
- **La plataforma** (sesión = `plataforma`, raíz) → ve **todo**.
- **Un externo de Tienda B** (tras la API, sesión = `tienda_b`) → ve **solo `b`**.

## Rol ≠ alcance (son ortogonales)

- El **rol** (`app_user`, `read_external`, `read_internal`, …) define la **capacidad** (CRUD vs lectura) y la **vía** (directo vs API).
- La **posición en el árbol** (el `current_tenant` de la sesión) define el **alcance** (qué subárbol).
- `read_external` (tras API) y `read_internal` (directo) **se mantienen separados por vía de acceso**: el RLS es el
  mismo, pero la vía **retroalimenta** la gobernanza (auditoría y scoping distintos).
- **`data_engineer`** opera en **posición raíz** → ve todo por la **misma** política (NO `BYPASSRLS`): una sola regla, sin exenciones.
  Tampoco hereda los privilegios de `data_owner` (membresía `WITH INHERIT FALSE`): sin contexto de tenant, ve cero filas.

## Dónde aplica el RLS

- **`app`** (operativo) y **`gold`** (consumo externo) → política de subárbol.
- **`bronze`/`silver`** → no (cocina interna): el acceso lo deciden los grants de `03_grants.sql`.
- **`admin`** → no (se controla por grants).

## Cuándo se habilita

Es un **módulo listo y documentado, no forzado.** Un proyecto **mono-tenant** puede omitirlo. Para apps
multi-cliente (el caso típico), se habilita: tabla `app.tenants` + extensión `ltree` + la política de subárbol.

## Las tres reglas que sostienen el muro

Cada una cierra una fuga que se reprodujo en PostgreSQL 18 (las verifica `tests/database/test_aislamiento_rls.py`):

| Regla | Sin ella… |
|---|---|
| Membresía de `data_owner` **sin herencia** (`01_create_roles.sql`) | el miembro cuenta como dueño de las tablas y se salta el RLS |
| **`FORCE ROW LEVEL SECURITY`** en toda tabla con política | quien actúa como dueño (o una vista suya) lo ve todo; el dueño que deba escribir recibe una política explícita |
| Vistas expuestas con **`security_invoker = true`** | la vista consulta como su dueño y el lector ve filas de otros tenants |

## Dos modelos de aislamiento (y cuándo usar cada uno)

| Modelo | El muro es… | Cuándo |
|---|---|---|
| **Tablas compartidas + árbol `ltree` + RLS** (el de este documento) | una política | Muchos tenants pequeños o medianos; un solo esquema que evoluciona para todos |
| **Una base de datos por tenant** | la base misma | Pocos tenants pesados, regulados o con exigencia contractual de separación física |

En el modelo de base por tenant el árbol `ltree` sigue siendo útil, pero para la jerarquía de **unidades dentro**
del tenant (holding → empresas → sedes). Los roles son del **servidor** (globales), así que `admin/` se aplica
igual; las migraciones corren una vez por base, y `pg_cron` agenda las demás con `cron.schedule_in_database`.

> **Cuidado con el término.** *Tenant* es **quien contrata la plataforma**. No confundirlo con la **institución de
> origen** de un dato (quién lo reportó o produjo): esa es una columna del dato, no un muro de acceso.

## Notas de implementación

- Indexar `path` con **GiST** para que el chequeo de subárbol no pese en cada consulta.
- La app es **responsable** de fijar `current_tenant` correcto tras el login; el **RLS lo aplica** (es la fuerza que no se puede olvidar).
- El contexto se fija **por transacción**, nunca por sesión: con un pool de conexiones, un `SET` de sesión queda
  pegado y la siguiente petición hereda el tenant anterior.
- Al ser la jerarquía bitemporal, una reorganización (mover una sucursal de cliente) queda **auditada y reconstruible**.

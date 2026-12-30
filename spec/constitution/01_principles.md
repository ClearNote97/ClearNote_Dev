<!--
====================================================================
 01 — PRINCIPIOS  ·  Nivel 1 (Constitución)
--------------------------------------------------------------------
 CONTENIDO FIJO de ClearNote_Dev: estos principios rigen para TODO
 proyecto nacido de esta plantilla. Se tocan poco y con intención;
 cambiarlos es cambiar la doctrina, no configurar un proyecto.
 Si un principio choca con un proyecto puntual, se documenta la
 excepción en un ADR (docs/decisions/), no se borra el principio.
====================================================================
-->

# 01 — Principios (lo no-negociable)

Estos son los principios que **no se negocian** por conveniencia de una entrega. Cuando haya duda
sobre cómo actuar, se resuelve a favor de estos principios. El orden es de prioridad: si dos
principios chocan, gana el de arriba.

## Principio rector: «Claridad es Cariño»

Hacer las cosas claras es una forma de cuidar a quien las usa. Hacia aquí apuntan todos los demás: **si algo no se
entiende a la primera, está sin terminar**. Decide los empates de diseño; no autoriza a saltarse ningún principio.

- Cada pantalla responde **qué pasa, por qué y qué hago ahora**, con la conclusión primero.
- Ninguna cifra sola, ningún término sin explicar y **una** acción sugerida, no diez.
- Todo error dice **qué pasó, qué se conservó y qué hacer**, junto a lo que falló y sin culpar. Nada falla en silencio.
- La seguridad se nota poco: si un control vuelve tedioso el trabajo diario, se **rediseña** el control (no se quita).
- **Cada spec incluye al menos un criterio de aceptación que compruebe este principio**, y llena su sección
  **Honestidad**: qué no puede comprobar la persona y cómo se lo demuestra el producto.

Las reglas completas, para cualquier tipo de producto, están en [`docs/contrato/principios.md`](../../docs/contrato/principios.md). Cómo se aplican a
pantallas, botones, esperas y nombres está en [`docs/estandar/`](../../docs/estandar/INICIO.md), que detalla esta constitución y nunca
manda sobre ella.

## 1. Spec-first (el spec manda)

Nada se construye sin que antes exista lo que **debe ser verdad**. El flujo es
`Constitución → Spec → Plan → Tareas → Implementación`, y la jerarquía de verdad es
`Constitución > Spec de feature > Plan/Contratos > Tareas > Código`.

- **`spec/` es prescriptivo** (lo que debe ser verdad); **`docs/` es descriptivo** (cómo y por qué quedó así).
  Fallan distinto: si el código ≠ spec, **el código está mal**; si los docs ≠ realidad, **los docs están mal**.
- No se abre código de una feature sin su `spec.md` (qué + criterios de aceptación).

## 2. Test-first (el gate)

Nada se da por bueno sin pasar por `tests/`. La verificación es la frontera entre "lo intenté" y "funciona".

- Todo **bug** corregido lleva **primero** un test que lo reproduce, y luego el fix.
- Cobertura mínima por unidad: **happy path + edge cases + estado vacío**.
- Los tests de **aceptación** (`tests/acceptance/`) validan la feature contra su `spec.md`.

## 3. Reproducibilidad (nada "funciona en mi máquina")

El entorno es parte del entregable. Cualquiera —humano o agente— debe poder levantar y reproducir.

- Se trabaja **dentro del contenedor** (Docker + Dev Containers); `uv.lock` **se versiona**.
- Los cambios de esquema se materializan con **migraciones Alembic**, nunca a mano sobre la DB.
- Determinismo: sin datos aleatorios ni rutas absolutas en el código.

## 4. Seguridad por defecto

La opción segura es la que viene de fábrica; relajarla es una decisión explícita y trazable.

- **Cero credenciales en el repo.** Secretos por archivo (`*_FILE` / Docker secrets); `.env` en `.gitignore`;
  placeholders en `.env.example`. Una clave que se expuso **se cambia**; borrarla no basta
  ([CB-023](../../docs/estandar/reglas/CB-023.md)).
- **Least-privilege** en la base de datos: roles acotados, `REVOKE public`, RLS activo (ver `docs/architecture/gobernanza-db.md`).
- ⭐ **Regla de dos aprobadores:** cualquier cambio que **desactive o altere RLS o auditoría** exige
  **dos revisores humanos** (branch protection + CODEOWNERS). No hay atajo de una sola persona.
- **En el producto, lo irreversible se confirma** y dice exactamente qué se pierde. Lo que se puede revertir no pregunta:
  se hace y ofrece «Deshacer» o papelera, porque una pregunta que sale siempre se acepta sin leer
  ([CB-011](../../docs/estandar/reglas/CB-011.md)).
- **El agente sí pide permiso siempre** antes de borrar, publicar o escribir fuera del proyecto ([contrato](../../README_AGENTS.md)).
- Endpoints de test/debug no llegan a producción, y los datos reales de personas no llegan a las pruebas
  ([CB-025](../../docs/estandar/reglas/CB-025.md)).

## 5. Gobernanza de datos explícita

Los datos no se guardan "y ya": cada tabla declara su naturaleza al nacer.

- Al crear una tabla de estado/referencia se decide y documenta: **¿bitemporal?**, **¿PII?**
  (tratamiento omit/mask/hash), **¿tenant-scoped (RLS)?**.
- Antes de «¿cómo se trata este dato personal?» va **«¿hace falta guardarlo?»**: sin un para qué, no entra; con él, se dice
  cuándo se borra ([CB-024](../../docs/estandar/reglas/CB-024.md)).
- Toda tabla dice **qué representa cada fila** antes de elegir columnas ([CB-018](../../docs/estandar/reglas/CB-018.md)).
- **Cómo responder «¿bitemporal?»:** se guarda la historia cuando el cambio es real y alguien preguntará por el pasado; un
  error solo se corrige ([CB-019](../../docs/estandar/reglas/CB-019.md)). Es bitemporal si además importa saber qué
  decía el sistema en cada momento.
- La **identidad de los actores** se modela con surrogate (`person_id`) + documentos versionados, para permitir anonimización.
- La **auditoría** cubre todas las capas con granularidad adecuada (fila / job / bitemporal de gobernanza).

## 6. Documentación como parte del trabajo (no un extra)

Un cambio no está terminado hasta que es entendible por tu yo futuro y por cualquier agente en una sesión nueva.

- El **README de cada carpeta** explica por qué existe; se mantiene vivo.
- El **diccionario de datos** (`docs/data-dictionary/`) se actualiza cuando cambia el esquema.
- Las **decisiones no triviales** se registran como ADR (`docs/decisions/`).

## 7. Simplicidad — no sobrediseñar

La complejidad se paga siempre; se agrega solo cuando el problema la exige, no "por si acaso".

- Los opcionales del stack (frameworks, orquestadores) se **activan cuando se necesitan**, no antes.
- **Un** framework por rol (una UI, un ORM). No mezclar motores que compiten (ver `03_stack`).
- Preferir lo explícito y legible sobre lo ingenioso.
- **Empezar junto y separar después:** otro servicio, base o repositorio exige una razón escrita
  ([CB-003](../../docs/estandar/reglas/CB-003.md)).
- **Anti-atasco:** si la complejidad crece sin resolver (2+ intentos fallidos), **parar y replantear** desde
  otra perspectiva, o pedir conversación. Amontonar complejidad no es progreso.

## 8. Hipermodularidad

Cada pieza hace **una** cosa, se lee de una sentada, se prueba sola y se cambia sin arrastrar a las demás. La estructura
de `src/` **no es decorativa: son fronteras.**

- **Tamaño:** archivos de **200 líneas** como máximo (tope duro 250, a lo sumo el 10 % por encima de 200); clases de 150;
  `app.py` solo arranca (unas 40). Lo hace cumplir `tests/test_estructura.py`.
- **Respeta las capas de `src/`:** backend (`api` → `use_cases` → `services`), frontend
  (`components`/`views`/`state`), database (`models`/`repositories`). No se cruzan.
- **Núcleo puro, con puertos y adaptadores:** la lógica del negocio no importa la UI, la API ni la base de datos.
  Cambiar el framework de UI o el motor de datos debe tocar **una zona, no todo**. Ese desacople es lo que hace viable
  el Python-first *abierto* (ver `03_stack`).
- **Acopla por contrato** (esquemas, `services`), nunca alcanzando "hacia adentro" de otro módulo. Colaboradores, no herencia.
- La dirección de las capas la vigila `tests/test_capas.py`.
- **Se divide por responsabilidad, no por líneas,** y solo si el conjunto queda más simple
  ([módulos y límites](../../docs/estandar/temas/modulos.md)). Pasar de 200 es una alarma para revisar. Convive con el
  principio 7: más archivos sí, más abstracciones no.

---

> Estos principios son el "cómo" permanente. El "qué" (00_purpose), el "hasta dónde" (02_scope)
> y el "con qué" (03_stack) se leen a su luz.

# Proyecto nuevo, adoptado o ya en marcha

Esta es la diferencia clave al arrancar. **El comportamiento del `postCreateCommand` (que llama a `init.sh`) cambia según en qué estado estés.**

## 🟢 Estado 0 — Proyecto recién nacido (antes del primer `uv`)

**Cómo se reconoce:** no hay `uv.lock` ni `.venv`. El contenedor nunca se ha construido.

> La plantilla se entrega **a propósito** en Estado 0, con una **única** fuente de dependencias según la plantilla: la de análisis trae `pyproject.toml` (con **grupos** que se encienden en `default-groups`); la de aplicaciones trae `requirements.txt`. Lo que falta (`uv.lock` y, en la segunda, `pyproject.toml`) se genera al construir el contenedor. No hay que crearlo a mano ni "arreglar" su ausencia.

**Qué pasa al hacer Reopen in Container (primera vez):**
- Con `pyproject.toml`: `uv lock` → `uv sync` (instala la base y solo los grupos encendidos).
- Solo con `requirements.txt`: `uv init --no-package --no-workspace .` → elimina el `main.py` por defecto → `uv add -r requirements.txt`.
- **Resultado:** quedan `pyproject.toml` y `uv.lock`. **Esto es un cambio que hay que commitear** (consolida el entorno reproducible).

**Qué hacemos juntos en esta primera sesión:**
1. Definir el **objetivo concreto** del proyecto (qué ingiere, qué produce).
2. **Conversación seria del stack.** Python-first es el punto de partida, pero **no se asume**: se resuelven las
   *preguntas de arranque* (tipo de interfaz y framework; ¿solo Python u otros lenguajes en algún borde?; DB/ORM;
   analítica; API; despliegue). En apps SDD las preguntas viven en `spec/constitution/03_stack.md` y se registran ahí;
   en plantillas de datos, el eje SQL/no-SQL ([tipo de trabajo](./practicas.md)). *(Opcional: para conducir la interrogación puedes usar una skill
   de interrogatorio de requisitos de tu herramienta.)*
3. Poblar el `.env` con las credenciales reales (nunca se versiona; ya está en `.gitignore`).
4. Confirmar la convención de carpetas ([carpetas](./carpetas-y-docs.md)): `sandbox/`, `tests/`, `output/` con su `README.md`, y `sandbox/*` ignorado salvo su README y `sandbox/notebooks/`.
5. (Opcional, según el agente) Sentar la **memoria del proyecto** (contexto persistente entre sesiones) — p. ej. en **[Helix](https://github.com/ftuga/helix_asisten)**, con `/helix-analiza`.
6. Commitear `pyproject.toml` + `uv.lock` recién generados.

## 🟠 Adoptar la plantilla sobre un proyecto que ya existe

No se adapta en sitio. El proyecto original se conserva **intacto** en `docs/legacy/` (o se deja en su repo y se
referencia): es la **línea base** contra la que se mide cada mejora. Se recupera por etapas a la estructura de la
plantilla, y cada etapa se compara contra lo que producía el original (mismas cifras, mismas salidas) antes de
darla por buena. Si el proyecto ya tiene git, **no se borra `.git`**: la historia se conserva. Y antes de fijar la
versión de Python, se verifica que las dependencias del proyecto tengan *wheels* para ella.

## 🔵 Estado N — Sesiones siguientes (ya funcionando)

**Cómo se reconoce:** ya existen `pyproject.toml` **y** `uv.lock`. El `.env`, `tests/`, `sandbox/` y la memoria del agente ya están.

**Qué pasa al hacer Reopen in Container:**
- El `postCreateCommand` ve el `uv.lock` y ejecuta `uv sync --locked` → entorno **idéntico y reproducible**, rápido, sin regenerar nada.

**Qué hacemos juntos:**
1. Arrancas el contenedor; yo lo detecto con `docker ps`.
2. Retomamos contexto (el agente carga la memoria del proyecto; si hay commits nuevos, lo advierto — [sesión](./sesion.md), paso 4).
3. Trabajo normal: edito en el host → verifico con `docker exec` en `sandbox/` + `tests/` → solo lo comprobado pasa a `output/` o al código real.

> **Regla:** si algún día `uv.lock` cambia (agregamos/actualizamos dependencias), ese cambio **se commitea**. El lockfile es la garantía de reproducibilidad.

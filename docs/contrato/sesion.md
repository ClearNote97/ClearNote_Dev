# Sesión: arranque, contenedor y trabajo en paralelo

## El modelo mental: dos mundos separados

Cuando abres el proyecto con **Reopen in Container**, existen dos entornos que **no se mezclan**:

| | **Host (tu WSL)** | **Contenedor (Dev Container)** |
|---|---|---|
| Qué vive ahí | El **agente de IA** (Claude Code / OpenCode / [Helix](https://github.com/ftuga/helix_asisten)) + su contexto: memoria, skills, hooks | El **runtime real**: Python, `uv`, drivers de BD, conexión a la base de datos |
| Rol | El **cerebro** — proceso, criterio, metodología | Las **manos** — ejecución y verificación real |
| ¿Se desecha? | **No.** Es tu base permanente, como VS Code | **Sí.** Lo botas al terminar; el host queda limpio |

**Regla de oro:** lo que no quieres instalar en el host es el *toolchain del proyecto* — y ese ya vive en el contenedor. El **agente** en el host **no es basura de proyecto**, es tu herramienta permanente.

Al terminar, botas contenedor + imagen: el host (WSL + tu agente) queda intacto. Siempre trabajamos desde **WSL**.

## Ritual de arranque de cada sesión

El arranque tiene **dos manos**: lo que haces **tú** (setup físico) y lo que hago **yo** (el agente). Primero lo **cognitivo** (entender *qué* vamos a hacer), después lo **físico** (confirmar que las manos están listas).

### Lo que hago yo (el agente), apenas veo `README_AGENTS.md` en el repo

```
1. TIPO DE TRABAJO (Eje 1) — infiero-y-confirmo.
   Deduzco del repo y te pido confirmación explícita:
   "Veo que es un proyecto de datos con SQL, ¿vamos hoy por analítica?"
   Siempre hay un momento de confirmación. Si es investigación, lo marco como flag.

2. SQL (Eje 2) — lo detecto por los grupos encendidos o las carpetas (practicas.md); si hay duda, te pregunto.

3. MEMORIA del proyecto — la cargo si existe. Si es la primera vez, la creo con esta dinámica
   (scope de proyecto, no global) y la apunto a la fuente de verdad en docs/ (carpetas-y-docs.md).

4. FRESCURA (staleness) — si hay commits más nuevos que la memoria, te aviso ANTES de operar.

5. PUENTE de ejecución — docker ps. Si el contenedor no está arriba, te lo pido
   (no corro en el host). Distingo Estado 0 vs Estado N (proyecto-nuevo.md).

6. SALUD — corro `bash scripts/smoke-test.sh` (si el proyecto lo trae). Si hay ⚠️ o ❌
   (p. ej. la carpeta se renombró, falta configuración o un guard se rompió), te lo reporto ANTES de operar.

7. OBJETIVO concreto de la sesión — lo confirmamos y arrancamos.
```

### Lo que haces tú (setup físico)

```
□ Abriste el proyecto en VS Code → Reopen in Container (Ctrl+Shift+P).
□ Esperaste a que el postCreateCommand termine (uv sync o uv init según el estado, proyecto-nuevo.md).
□ ¿Es Estado 0? → definimos objetivo, poblamos .env, confirmamos sandbox/ + tests/ + output/,
  commiteamos pyproject.toml + uv.lock.
□ ¿Es Estado N? → verificas que .env exista y que el contenedor esté arriba.
□ Lanzaste el agente (Claude Code / OpenCode / [Helix](https://github.com/ftuga/helix_asisten)) desde una terminal WSL del host (no la integrada del contenedor).
□ Confirmamos el puente: docker ps → docker exec ... python --version (llega al runtime real).
```

## Cómo nos conectamos (sin puertos, sin instalarme en el contenedor)

**No me instalas dentro del contenedor.** Sumaría peso a cada imagen sin necesidad. En vez de eso:

- Yo corro en el **host** (el agente, vivo al 100%).
- Los archivos se comparten solos por el **bind-mount** del workspace: yo edito en el host, tú lo ves en VS Code al instante, y al revés.
- Para **ejecutar y comprobar** dentro del runtime real, uso el canal nativo de Docker — **`docker exec`**, no un puerto de red:

```bash
docker ps                                          # descubro el contenedor que VS Code levantó
docker exec -w /workspaces/<NOMBRE-DEL-PROYECTO> <ID> \
    uv run python scripts/run_pipeline.py           # corro DENTRO del contenedor, sin instalar nada ahí
```

> `<NOMBRE-DEL-PROYECTO>` = el nombre de la carpeta (VS Code monta el workspace en `/workspaces/<carpeta>`).
> `<ID>` = el id/nombre que aparece en `docker ps`.

**Costo en disco de tenerme:** cero. Nunca toco el interior del contenedor; solo ejecuto a través de él.

## La dinámica en paralelo

Con el contenedor activo, trabajamos a la vez:

- **Tú** editas/revisas en VS Code (dentro del contenedor) y das dirección.
- **Yo** (desde una terminal WSL del host) edito código, y cuando toca **verificar** ejecuto vía `docker exec` y **leo la salida real** (stdout, stderr, exit code) — no supongo que funciona: lo compruebo.

Me entero de lo que pasa por **dos vías**:
1. **`docker exec`** → para *ejecutar* y capturar comportamiento vivo (una query, un traceback, un `df.shape`).
2. **Lectura de archivos** → todo el workspace lo leo directo desde el host (no necesito `docker exec` para leer, solo para correr).

### Un «procede» autoriza una sola etapa

- Te muestro el plan **por etapas**. Tu «procede» vale para la etapa propuesta; al terminarla te digo qué quedó, qué no,
  y espero tu visto bueno para la siguiente.
- **La excepción es explícita** («procede con todo», «sigue hasta terminar»). Vale para lo que el plan mostró y termina
  donde el plan dijo. Si aparece algo nuevo, pregunto.
- Publicar, borrar o escribir fuera del proyecto se confirma siempre aparte.

## Lo que el agente guarda en su memoria

**Instrucción de persistencia:** la primera vez que encuentre este contrato en un proyecto, guardo esta dinámica en la **memoria del agente de ESE proyecto** (scope de proyecto, no global) y la cargo al inicio de cada sesión, para no depender de releer estos archivos cada vez. La **fuente de verdad de las decisiones** vive en `docs/` ([documentación](./carpetas-y-docs.md)); mi memoria **apunta a ella**, no guarda copia divergente. Si la memoria ya existe, la respeto y la actualizo solo si la dinámica cambia.

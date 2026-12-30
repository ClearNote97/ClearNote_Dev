# Carpetas y documentación

## Convención de carpetas: proteger el entregable

La convención **depende del tipo de trabajo** (Eje 1 de [prácticas](./practicas.md)). Dos variantes, un mismo principio: **separar el tanteo de lo verificado y proteger el entregable.**

### Variante A — Trabajo con datos (analítica / DS / investigación)

```
sandbox/    → experimentos desechables. Su CONTENIDO no se versiona; aquí se rompe sin miedo.
              Excepción: sandbox/notebooks/, la exploración que vale la pena conservar.
tests/      → verificación formal (pytest): happy path + edge + caso vacío. El gate.
output/     → SOLO resultados finales, ya verificados. El entregable real.
```
**Flujo:** `sandbox/` → `tests/` → `output/`. Nada llega a `output/` sin pasar el gate.

### Variante B — Desarrollo de aplicaciones (Spec-Driven Development)

```
spec/       → lo que DEBE ser verdad (constitución, features, plan, contratos). Prescriptivo.
src/        → la implementación (arquitectura limpia).
tests/      → verificación: unit (espejo de src) + acceptance (por feature, contra el spec).
docs/       → cómo y por qué es así lo construido. Descriptivo.
sandbox/    → explorar: experimentos sueltos y sandbox/notebooks/.
infra/      → instalar y publicar: imágenes, proxy y lo de abajo.
  packaging/  → distribuir el producto (paquete, ejecutable, instalador). Se borra si no aplica.
  deploy/     → desplegar a un servidor (compose de producción, proxy). Se borra si no aplica.
```
**Sin `output/`:** el entregable es el código / la app corriendo. Los outputs de analítica van a su casa
(la DB `gold`, `data/storage/`), **nunca** a una carpeta única ni dentro de `src/`.

**Universal en ambas variantes:** `tests/` siempre, `docs/` siempre, con `docs/contrato/` y `docs/estandar/`
(copias idénticas en todos los proyectos) y `docs/agentes/` (los agentes que usa este): son lo único de `docs/` que da reglas en vez de describir; `assets/` para todo lo visual del proyecto
(marca, imágenes, íconos, fuentes, diagramas), `README.md` por carpeta, y el patrón de placeholders. Las salidas de
empaquetado (`build/`, `dist/`) nunca se versionan.

### La estructura viaja; el contenido depende de su sensibilidad

Las **carpetas** existen desde el nacimiento del repo (para que la estructura viaje con la plantilla), aunque estén vacías. Cada carpeta lleva un **`README.md`** que cumple **doble función**: sostiene la carpeta en git (git no versiona carpetas vacías) **y** la documenta en 2–3 líneas (un mini-README que explica *por qué existe*). No usamos `.gitkeep` (es oculto y por convención va vacío).

**Una carpeta nueva en la raíz tiene que ganarse el puesto:** antes, busca el tema al que pertenece y ponla ahí. La raíz es lo
primero que se ve; con pocas carpetas se entiende de una mirada.

En `sandbox/`, ignoramos el **contenido**, pero conservamos su `README.md` y los notebooks. En el `.gitignore`:

```gitignore
sandbox/*
!sandbox/README.md
!sandbox/notebooks/
```

Así la **carpeta y su explicación viajan** con la plantilla, pero **la basura de experimentos nunca se commitea**. `tests/` y `output/` se versionan completos.

## Estándar de documentación (cuatro capas)

La documentación debe ser **fácil de entender para tus yos futuros y para mí en sesiones nuevas**. Por eso cada pieza tiene **dueño y audiencia claros**:

| Capa | Archivo(s) | Qué contiene | Audiencia |
|---|---|---|---|
| **1. Cómo trabajamos** | `README_AGENTS.md`, `docs/contrato/` y `docs/estandar/` | El contrato agente ⇄ tú (inicio y temas) y las buenas prácticas al detalle. Genéricos, iguales en cada repo | Tú + yo |
| **2. Qué es el proyecto** | `README.md` (raíz) | Objetivo, qué ingiere/produce, cómo se corre, stack (único por repo) — **documento vivo** | Todos |
| **3. Por qué se decidió** | Bitácora de decisiones en `docs/` | Decisiones de diseño no triviales + su *por qué* | Tú + yo (futuro) |
| **4. Qué hace cada carpeta** | `README.md` por carpeta | Los mini-READMEs descritos arriba | Quien entra a la carpeta |

**Reglas del estándar:**

- **`README_AGENTS.md` y `README.md` son documentos separados** (uno es *cómo trabajamos*, el otro *qué es este proyecto*). No se fusionan.
- **Descubrimiento por el agente:** el contrato (`README_AGENTS.md`) es la **fuente de verdad**. Los agentes lo encuentran vía **`AGENTS.md`**
  (entrada estándar que auto-leen: apunta al contrato + lleva lo específico del proyecto) y **`CLAUDE.md`** (puntero fino → `AGENTS.md`, para Claude Code).
- **El `README.md` de proyecto es un documento VIVO.** En la plantilla trae una **línea base** (instalación + especificaciones técnicas), pensada para quien clona el repo. Cuando el requerimiento del proyecto queda **planificado**, esa línea base **no se amplía: se elimina y el `README.md` se reescribe desde cero** como el README real del proyecto (objetivo, qué ingiere/produce, cómo se corre). A partir de ahí **se actualiza a medida que el trabajo avanza**.
- **Fuente única de verdad de las decisiones = un archivo humano-legible en `docs/`.** La bitácora de decisiones vive ordenada **ahí**, para que un humano la lea. La memoria del agente (p. ej. `.claude/memory/` en Claude Code) **apunta a ese archivo**, no guarda una copia divergente. Se sincronizan; **`docs/` manda**.
- **El set completo de documentación va en TODAS las plantillas**, no solo en las más grandes.

### `docs/` cuando es investigación académica

Con el flag de investigación encendido ([tipo de trabajo](./practicas.md)), en `docs/` vive **todo lo que se escribe del artículo**: el manuscrito (fuente), las referencias/bibliografía, notas de lectura, revisión de literatura. Esta subestructura **no existe a priori**: se materializa solo cuando defino que es investigación.

### Proceso ↔ entregable (dónde vive cada cosa)

`docs/` responde *"¿cómo y por qué?"* (conocimiento en construcción, iterativo, legible). `output/` responde *"¿cuál es el entregable final y verificado?"*.

| Cosa | Dónde | Por qué |
|---|---|---|
| Manuscrito (fuente), bibliografía, notas de lectura | **`docs/`** | Escritura viva, se edita mil veces |
| Paper final compilado (PDF), figuras/tablas finales | **`output/`** | Entregable cerrado que pasó revisión |
| Presentaciones (deck exportado que muestras) | **`output/presentaciones/`** | Entregable de comunicación; la fuente puede vivir en `docs/presentaciones/` mientras se arma |

> **El *gate* de `output/` también aplica a la escritura y lo visual — pero se verifica distinto.** Para entregables **computacionales**, el gate es un test (pytest, `df.shape`). Para entregables de **escritura o visuales** (paper, presentación), el gate es **tu revisión y aprobación**. Mismo principio en ambos: *nada llega a `output/` sin verificar*.

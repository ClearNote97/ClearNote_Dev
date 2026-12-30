# Prácticas por tipo de trabajo

## Los dos ejes de contexto (tipo de trabajo · SQL o no)

Antes de trabajar, yo (el agente) me sitúo con **dos ejes independientes**. Esto es **contexto de arranque**, no un cambio de motor: mi forma de operar es la misma; lo que cambia es que **entro sabiendo dónde estoy parado**.

**Eje 1 — Tipo de trabajo.** Define *dónde pongo el peso* (ver «Énfasis por tipo de trabajo», abajo):

| Familia | Incluye |
|---|---|
| **Desarrollo de Aplicaciones** | Apps, sistemas, código de producto |
| **Trabajo con datos** | Analítica · Ciencia de Datos · Investigación Académica |

> Los tres trabajos con datos son la **misma base**. La **investigación académica** es un **flag** encima de "trabajo con datos": enciende una capa extra de rigor (trazabilidad de fuentes, control de alucinaciones, revisión de literatura) y hace aparecer la subestructura de `docs/` del artículo ([documentación](./carpetas-y-docs.md)). No es un tercer tipo.

**Eje 2 — ¿SQL o no?** Independiente del anterior. Hay plantillas pensadas para **conectarse a bases SQL** y plantillas que **no**. Lo detecto por los **grupos encendidos** en `pyproject.toml` (`default-groups` con `mssql`, `postgres` u `oracle`) o, si el proyecto no usa grupos, por sus carpetas y los prefijos `PG_`/`MSSQL_` en `.env`; si hay duda, **te pregunto**. Si el proyecto es SQL, aplican el tema [SQL](./sql.md).

## Mejores prácticas

Las de módulos, lenguaje, pantallas, mensajes, flujos de datos, indicadores, seguridad y modelos están en
[`docs/estandar/`](../estandar/INICIO.md); aquí, las de lectura de datos, pruebas y operación.

### Transversales (aplican a TODO tipo de trabajo)

- **Reproducibilidad** — estándar universal, no exclusivo de datos: `uv.lock` versionado, semillas fijas, entorno determinista. Si `uv.lock` cambia, se commitea.
- **Tests** — SIEMPRE fundamentales para la rigurosidad, en las tres ramas. Todo bug corregido lleva un **test que lo reproduce antes del fix**; cubrir happy path + edge case + caso vacío.
- **Un arreglo se prueba con el caso difícil.** Antes de darlo por hecho: ¿esta prueba falla con el código viejo?, ¿y con
  una entrada más corta, más grande o más rara? Si un arreglo rompe una prueba vieja, se lee la prueba contra lo
  acordado antes de tocar el código: a veces la equivocada es ella.
- **Corridas deterministas.** La **fecha de corte entra por parámetro**, nunca `now()`/`today()`, y queda sellada
  en el entregable y en el reporte de la corrida: correr dos veces el mismo corte da el mismo resultado. Ojo: el
  contenedor vive en **UTC**; una fecha de negocio se calcula en la zona horaria del negocio.
- **Los identificadores son texto.** Se leen con `dtype=str` y nunca pasan por `astype(int)` (se pierden los ceros a
  la izquierda y aparece `.0` cuando hay vacíos). Una llave compuesta se arma en **un solo lugar**, de forma
  idempotente (armarla dos veces no le vuelve a poner el prefijo).
- **Las fechas y los decimales se leen con su formato declarado** (`%d/%m/%Y`, coma decimal), nunca adivinado:
  `03/04/2026` puede salir como 3 de abril o como 4 de marzo sin dar error. Lo que no convierte **falla**; perder
  valores es una decisión explícita y queda contada.
- **Los insumos cambian sin avisar.** Al leer se valida el esquema y se reporta la **lista exacta** de columnas
  faltantes; la hoja se reconoce por sus columnas, no solo por su nombre; el encoding es explícito (`utf-8` →
  `utf-8-sig` → `cp1252`). Antes de dar por lista una fuente, un **piloto con un archivo real**: «cargó sin error»
  con 0 filas o 0 columnas mapeadas es una bandera roja.
- **Medir antes de construir.** Una hipótesis (un número de un PDF, una cola «que hará falta») se verifica con datos
  reales antes de convertirla en código.
- **Autorización — en el servicio, no solo en la UI.** Ocultar botones por rol es UX, no seguridad: el guard que valida el rol vive en el **servicio** (defensa en profundidad, UI oculta + servicio valida). Y nunca permitas desactivar o degradar al **último admin activo** (anti-lockout: te dejaría fuera del módulo de administración).

### Énfasis por tipo de trabajo (solo contexto: *dónde pongo el peso*)

| Rama | Énfasis específico | Entregable típico |
|---|---|---|
| **Desarrollo de apps** | Arquitectura limpia, `code-review` antes de dar por completo, seguridad en auth/endpoints | Código de producto |
| **Trabajo con datos** (analítica/DS) | Gate `sandbox→tests→output`, procedencia del dato, estándar SQL cuando aplica ([SQL](./sql.md)) | Dataset / reporte / figuras en `output/` |
| **+ Flag investigación** | Sobre datos: rigor de citas y trazabilidad de fuentes, revisión de literatura, manuscrito en `docs/`, y una capa de skills propias del énfasis (control de alucinaciones) | Paper en `output/`, manuscrito en `docs/` |

> **No enumero agentes ni skills concretos aquí**: los uso según se van necesitando. El contrato debe ser estable y legible, no un catálogo que envejece. El detalle vive en la memoria del agente del proyecto.

## Higiene (cada regla nació de un incidente real)

- **Un gate no esconde su código de salida.** Con tubería (`pytest | tail`) se usa `set -o pipefail`, o el gate va
  sin tubería: `prueba | tail && git commit` llegó a commitear una prueba roja.
- **Se agrega al commit por ruta** (`git add <ruta>`), no `git add -A` a ciegas. Con más de un agente en el mismo
  árbol, nada de `git stash` (se pisan): cada uno en su `git worktree`.
- **Nada se borra en el origen sin copia verificada.** Nube, correo, una fuente: primero la copia en otro lugar,
  verificada por hash; después el borrado. También en los pasos manuales que yo te pida hacer.
- **Escritura atómica.** Lo nuevo se escribe aparte y reemplaza a lo anterior al final; nunca se destruye el
  resultado anterior antes de tener el nuevo completo.
- **Los contratos copiados se excluyen del formateador.** `ruff format` también reformatea los bloques de código de
  los `.md`: `README_AGENTS.md` y `docs/contrato/` van en `extend-exclude` para que sigan idénticos en todos los proyectos.
- **Binarios fijados con la versión de seguridad vigente** (no la que se recuerda de memoria) y verificados con su
  checksum oficial. El `ARG` se llama `PIN_<HERRAMIENTA>_VERSION`: varias herramientas leen las variables con su
  propio prefijo (`RCLONE_*`, `AWS_*`) como opciones y el build se rompe.

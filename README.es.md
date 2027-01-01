<div align="center">

<img src="./assets/diagrams/banner.svg" alt="ClearNote_Dev — Plantilla para desarrollo de aplicaciones (Spec-Driven)" width="100%">

<p>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/uv-package%20manager-DE5FE9" alt="uv">
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 18">
  <img src="https://img.shields.io/badge/Dev_Container-Docker-2496ED?logo=docker&logoColor=white" alt="Dev Container">
  <img src="https://img.shields.io/badge/Spec--Driven-Development-0A7E8C" alt="SDD">
  <img src="https://img.shields.io/badge/AI_agent-ready-10A37F" alt="AI agent ready">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT">
</p>

<p><em>Del spec al código — aplicaciones full-stack en Python, reproducibles y gobernadas.</em></p>

<a href="#-puesta-en-marcha-quickstart"><b>Puesta en marcha</b></a> &nbsp;·&nbsp; <a href="#-estructura-del-proyecto"><b>Estructura</b></a> &nbsp;·&nbsp; <a href="#-roster-de-agentes-de-ia-docsagents"><b>Agentes</b></a> &nbsp;·&nbsp; <a href="./README_AGENTS.md"><b>Contrato de trabajo</b></a>

<a href="./README.md">English</a> &nbsp;·&nbsp; <b>Español</b>

<sub>El resto de la documentación está en inglés.</sub>

</div>

<br>

Plantilla **insignia** para construir **aplicaciones full-stack en Python** de forma reproducible y portable
(**VS Code + Dev Containers + Docker + `uv`**), siguiendo **Spec-Driven Development (SDD)**: el diseño y la
documentación guían el código, no al revés.

Tres principios la orientan: **«Claridad es Cariño»** (lo que se entrega se entiende a la primera),
**hipermodularidad** (piezas pequeñas, de un solo propósito, con su prueba) y **«Espera lo mejor y prepárate para lo peor»**
(lo de todos los días es fácil, y cada falla cubierta se prueba provocándola). Están en
[`principles.md`](./docs/contract/principles.md). El detalle de cómo aplicarlos,
con la fuente de cada regla, está en [`docs/standard/`](./docs/standard/START.md).

> **¿Cómo se colabora con un agente de IA en este repo?** El agente entra por **`AGENTS.md`** (que auto-lee) y
> desde ahí llega al contrato **`README_AGENTS.md`** (agnóstico de herramienta). Este archivo es *qué es el
> proyecto y cómo está organizado*.

---

## 🔄 Flujo de trabajo

El mismo recorrido para cualquier aplicación. Cada paso tiene su carpeta y su comprobación; nada se da por terminado sin pasar por la verificación. El carril de abajo muestra **qué queda documentado** en cada paso: `spec/` dice lo que debe ser verdad y `docs/` explica lo construido y por qué ([carpetas y documentación](./docs/contract/folders-and-docs.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/diagrams/workflow-dark.svg">
  <img alt="Diagrama del flujo de trabajo de la plantilla" src="./assets/diagrams/workflow-light.svg" width="100%">
</picture>

---

## ✅ Prerequisitos (en el host / WSL)

Todo el entorno de dev vive en contenedores, así que en tu máquina solo necesitas **Docker + Docker Compose v2**
y **VS Code con Dev Containers**. *(Nada de Python/uv en el host — eso va dentro del contenedor.)*

| Requisito | Verifica | Si falta |
|---|---|---|
| **WSL 2** (Ubuntu) | `wsl -l -v` (en PowerShell) | `wsl --install -d Ubuntu` |
| **Docker Engine** (en WSL) | `docker --version` | ↓ *Docker en WSL* |
| **Docker Compose v2** | `docker compose version` → `v2.x+` | ↓ *Compose v2* |
| **VS Code + Dev Containers** | extensión instalada | instala `ms-vscode-remote.remote-containers` |
| **git** | `git --version` | `sudo apt-get install -y git` |

> Alternativa: **Docker Desktop (Windows)** con integración WSL ya trae Docker + Compose v2; en ese caso salta los dos bloques de abajo.

### Docker en WSL (Ubuntu, sin Docker Desktop)
```bash
sudo apt-get update && sudo apt-get install -y docker.io
sudo usermod -aG docker "$USER"   # usar docker sin sudo (reabre la terminal después)
sudo service docker start          # arranca el daemon (WSL no trae systemd por defecto)
docker run --rm hello-world        # verificación
```

### Docker Compose v2 (plugin) — user-space, sin sudo
```bash
mkdir -p ~/.docker/cli-plugins
curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
  -o ~/.docker/cli-plugins/docker-compose
chmod +x ~/.docker/cli-plugins/docker-compose
docker compose version             # debe responder v2.x+
```
> Alternativa con apt: `sudo apt-get install -y docker-compose-v2`.

---

## 🚀 Puesta en marcha (Quickstart)

> Requiere los **Prerequisitos** de arriba (Docker + Compose v2 + Dev Containers).

### 1. Clona la plantilla

**Por HTTPS:**
```bash
git clone https://github.com/ClearNote97/ClearNote_Dev.git
cd ClearNote_Dev
```

**Por SSH:**
```bash
git clone git@github.com:ClearNote97/ClearNote_Dev.git
cd ClearNote_Dev
```

### 2. Elimina el historial de la plantilla

Esto es una **plantilla, no un proyecto en sí**: soltar el historial git que trae es **obligatorio**.
```bash
rm -rf .git
```

### 3. Renombra la carpeta

Ponle el nombre de tu proyecto (reemplaza `mi-proyecto`, en minúsculas-con-guiones):
```bash
cd ..
mv ClearNote_Dev mi-proyecto
cd mi-proyecto
```
> 💡 **Ese nombre es tu `APP_NAME`.** Al hacer _Reopen in Container_, el `initializeCommand` lo toma automáticamente
> del nombre de la carpeta y lo escribe en `.env` — así el mount (`${APP_NAME}`) y el workspace nunca divergen.

### 4. Inicializa tu propio repositorio *(opcional)*
```bash
git init -b main
git add .
git commit -m "Proyecto inicial basado en la plantilla ClearNote_Dev"
```
Y, si quieres conectarlo a un remoto:
```bash
git remote add origin https://github.com/tu_usuario/tu_repositorio.git
git push -u origin main
```

### 5. Arranca

No hay que preparar nada a mano: `scripts/bootstrap-env.sh` deja listos `.env` y el secreto de la DB antes de
levantar (lo llaman el *Reopen* y `./init.sh`). Ambos caminos corren `init.sh` (que **autodetecta** el contexto):
build/DB → gobernanza → deps `uv` → migraciones → **`smoke-test`**.

- **Dev (recomendado) — _Reopen in Container_:** el `postCreateCommand` ejecuta **`init.sh` solo**. La DB ya está
  arriba (por `depends_on`), así que aplica gobernanza + deps + migraciones. **No tienes que pegar nada.**
- **Desde el host — un comando:**
  ```bash
  ./init.sh
  ```

Al terminar verás **`✅ ... listo`** y el resumen del smoke test. Ambos se pueden correr a mano cuando quieras:
```bash
bash scripts/bootstrap-env.sh   # .env + secreto de la DB (idempotente)
bash scripts/smoke-test.sh      # salud: carpeta↔APP_NAME, sintaxis, guards de DB, bootstrap, compose
```

**Nombres del proyecto.** `APP_NAME` sale del **nombre de la carpeta**, y si `DB_NAME`/`DB_USER` siguen en
placeholder se derivan de ella (`<carpeta>_db`, `<carpeta>_admin`). La contraseña se genera sola en
`secrets/db_password.txt` (nunca se versiona).

> **¿El puerto 5432 ya está ocupado?** Cambia `DB_HOST_PORT` en `.env`: es el puerto en tu máquina, abierto solo para ti
> (`127.0.0.1`). `DB_PORT` es el interno de los contenedores y no se toca.

> ⚠️ **Si quieres otros nombres o tu propia contraseña de DB, fíjalos ANTES del primer `up`.** Postgres bautiza la
> base, el usuario y la contraseña en su **primera** inicialización; cambiarlos después exige recrear el volumen.
> Y si renombras la carpeta, `smoke-test.sh` te avisa (el mount y el workspace dejarían de coincidir).

> **`APP_ENV` es el interruptor maestro** (`development` por defecto). En **dev** (devcontainer) `init.sh` corre solo. En
> **prod**, el despliegue lo hace tu orquestador y la gobernanza se aplica con
> `APP_ENV=prod ./src/database/admin/run-admin.sh` (el secreto se lee de `/run/secrets/`). Ver `docs/architecture/db-governance.md`.

> **¿Proyecto SIN base de datos?** (p. ej. una CLI/tool). Un **único interruptor** en `.env`: deja
> **`COMPOSE_PROFILES=`** vacío. El servicio `db` no se crea (compose no da *"no such service"*), `app-dev`
> arranca solo, e `init.sh` **detecta que no hay DB** y omite gobernanza + migraciones. No hay que comentar nada
> en `docker-compose.yml` ni en `devcontainer.json`. Para reactivarla: `COMPOSE_PROFILES=db`.

> **Estado 0 → N:** en un proyecto recién nacido, `init.sh` **genera** `pyproject.toml` + `uv.lock` (consolidan el
> entorno reproducible: **commitéalos**). Detalle en [`new-project.md`](./docs/contract/new-project.md).

---

## 🧭 Filosofía: Spec-Driven Development

**Invariante raíz:** el *spec* es la **fuente de verdad**; el código es su **implementación**. Nada se construye
sin spec; nada está "hecho" hasta que cumple su spec y pasa sus criterios de aceptación. El flujo es
**unidireccional hacia abajo** — si algo cambia, entra por el spec.

**Los 5 niveles** (cada uno con su *gate* de aprobación antes de bajar al siguiente):

| # | Nivel | Responde | Vive en |
|---|---|---|---|
| 1 | **Constitución** | ¿quiénes somos, qué no se negocia? | `spec/constitution/` |
| 2 | **Especificación** | el **QUÉ** y el **PORQUÉ** (criterios de aceptación) | `spec/features/` |
| 3 | **Plan** | el **CÓMO** (arquitectura, modelo de datos, contratos) | `spec/` |
| 4 | **Tareas** | descomposición accionable y testeable | `spec/features/NNN/` |
| 5 | **Implementación** | construir + **verificar contra el spec** | `src/` + `tests/` |

**`spec/` vs `docs/`** — la distinción clave:

- **`spec/` = lo que DEBE ser verdad** (prescriptivo, precede al código; el **código** se verifica contra él).
- **`docs/` = cómo y por qué es así** (descriptivo, narra lo construido; los **docs** se corrigen contra la realidad).
- Si `spec ≠ código` → el código está mal. Si `docs ≠ realidad` → los docs están mal.

---

## 📂 Estructura del proyecto

```
ClearNote_Dev/
├── spec/                        # 📜 lo que DEBE ser verdad (prescriptivo)
│   ├── constitution/            #   Nivel 1 — la capa que gobierna todo
│   │   ├── 00_purpose.md        #     por qué existe (misión + problema + para quién)
│   │   ├── 01_principles.md     #     lo NO-negociable (claridad es cariño, spec-first, test-first, seguridad, hipermodularidad, listos para las fallas…)
│   │   ├── 02_scope.md          #     qué está dentro y qué NO
│   │   └── 03_stack.md          #     fundación técnica y restricciones
│   ├── roadmap.md               #   hacia dónde va (planificación viva)
│   ├── contracts/               #   contratos TRANSVERSALES del sistema (OpenAPI, esquemas compartidos)
│   └── features/                #   Niveles 2-4 — una carpeta por feature
│       └── NNN_nombre/
│           ├── spec.md          #     Nivel 2 — el QUÉ + criterios de aceptación
│           ├── plan.md          #     Nivel 3 — el CÓMO
│           └── tasks.md         #     Nivel 4 — descomposición
│
├── docs/                        # 📖 cómo y por qué es así (descriptivo)
│   ├── architecture/            #   el sistema ensamblado, narrado (incluye doc del esquema DB)
│   ├── decisions/               #   ADRs (un archivo por decisión) + maestro consolidado a futuro
│   ├── business/                #   dominio: glosario, reglas de negocio explicadas
│   ├── contract/                #   🤝 cómo trabajamos, por temas (el inicio es README_AGENTS.md)
│   ├── standard/                #   📐 buenas prácticas con su fuente: START.md → tema → regla (se abre solo lo necesario)
│   ├── agents/                  #   🤖 roster de agentes (spec agnóstico) → se materializa a .claude/ o .opencode · juntas de auditoría
│   ├── audit/                   #   revisiones de seguridad, cumplimiento e informes de las juntas de auditoría
│   └── data-dictionary/         #   índice maestro + 1 archivo por tabla (subcarpeta por schema)
│
├── src/                         # ⚙️ Nivel 5 — implementación (cumple el spec)
│   ├── backend/                 #   api (entrada) · schemas (DTOs) · use_cases (operación de negocio) · services (reutilizable)
│   ├── database/                #   admin (SQL gobernanza) · app/{models,repositories} · medallion (bronze/silver/gold) · migrations · connection · session
│   ├── frontend/                #   views · components · state · layout · services · visuals
│   ├── analytics/               #   ml · statistics · tracking
│   ├── utils/                   #   helpers genéricos y portables
│   └── modules/                 #   opcional: una carpeta por área del negocio, cuando hay dos o más
│
├── tests/                       # ✅ verifica el spec
│   ├── backend/ … database/ … frontend/ … analytics/ … utils/   (unit — espejo de src/)
│   ├── acceptance/              #   "prueba de fuego" por feature (traza a spec/features/NNN)
│   └── test_structure.py · test_layers.py · test_modules.py · test_standard.py · test_contract.py   (vigilan tamaño, capas, módulos, estándar y contrato)
│
├── data/                        # 📦 datos (contenido no versionado): seeds · storage/{raw,processed,exports,mlmodels} · tests
├── sandbox/                     # 🔬 explorar: experimentos (no van a git) · notebooks/ (sí van)
├── scripts/                     # 🔧 operación: bootstrap-env.sh · smoke-test.sh
├── infra/                       # 🏗️ instalar y publicar
│   ├── db/                      #   imagen Postgres 18 + pgaudit/pg_cron
│   ├── nginx/                   #   reverse proxy (opcional)
│   ├── packaging/               #   distribuir el producto: paquete, ejecutable, instalador, notas de versión
│   └── deploy/                  #   despliegue a servidor
├── assets/                      # 🎨 lo visual del proyecto: marca · imagenes · iconos · fuentes · diagramas
├── secrets/                     # 🔐 secretos de desarrollo (contenido en .gitignore)
│
├── .github/workflows/           # 🧪 pruebas automáticas en GitHub
├── init.sh                      # 🚀 un comando: build+up+wait → gobernanza → deps → migraciones → smoke-test
├── docker-compose.yml           # db (imagen propia) + app-dev + servicios opcionales comentados
├── ruff.toml                    # lint y formato
├── AGENTS.md · CLAUDE.md        # entrada para agentes de IA → apuntan al contrato
└── README_AGENTS.md             # el contrato, página de inicio (el detalle, en docs/contract/)
```

### La lógica en una frase

**Constitución** gobierna → **Spec** define el *qué* → **Plan** el *cómo* → **Tareas** descomponen →
**`src/`** implementa → **`tests/`** verifica contra los criterios → **`docs/`** explica lo construido.

### Integración continua

`.github/workflows/tests.yml` levanta el proyecto con `init.sh` en cada `push` a `main` y en cada PR: arranque completo,
salud, lint, formato y pruebas, incluidas las de aislamiento contra PostgreSQL real.

### Un patrón que se repite: *granular + maestro*

Todo lo que crece en cantidad usa la misma forma: **muchos archivos pequeños y enfocados + un maestro que los
indexa**. Aplica a las **decisiones** (ADRs + maestro) y a los **diccionarios de datos** (uno por tabla + índice maestro).

### Arquitectura limpia (el viaje de una petición)

```
Frontend → api/ → schemas/ → use_cases/ → repositories/ → models/ + DB
            (entrada) (valida)  (orquesta)   (persiste)     (tablas)
                                    ↑
                               services/  (lógica reutilizable propia de la app)
```

Las **reglas de negocio** se aplican en 3 capas: el **modelo** (reglas de forma de un registro) → los
**`use_cases`/`services`** (reglas reales, de proceso) → la **DB** (`CHECK`/RLS/triggers, como red de seguridad).

### Frontera `database` ↔ `backend` (para no dudar dónde va cada cosa)

- **`database/`** = *define y transforma el dato*: DDL (incluidos los modelos **SQLModel**, que **son**
  definición de tabla), migraciones, SPs del medallion y **loaders** (archivo→`bronze`, "SP de etapa 0" en Python).
- **`backend/`** = *comportamiento*: servicios, casos de uso, auth, orquestación.
- **Enums con `CHECK`:** los valores canónicos viven en un módulo **puro** de `database` (sin SQLModel); el
  **modelo** los usa en su `CheckConstraint` y `backend` los importa para agregarles comportamiento. La
  dependencia solo va **`backend → database`**, nunca al revés.

> Regla de bolsillo: *dato en Postgres → `database`; comportamiento de la app → `backend`.*

---

## 🤖 Roster de agentes de IA (`docs/agents/`)

Además del contrato de colaboración (`README_AGENTS.md`), la plantilla declara **qué agentes especialistas
necesita**, de forma **agnóstica de herramienta**, en [`docs/agents/`](./docs/agents/) — es *SDD aplicado a los
agentes*. El agente en sesión (Claude Code / Helix **o** OpenCode) **materializa** ese spec a su formato nativo
(`.claude/agents/*.md` o `.opencode/agent/*.md`), reutilizando lo que el harness ya traiga.

Tres familias, alineadas con los tipos de trabajo del [contrato](./docs/contract/practices.md):

- **Núcleo (app):** `lead-architect` (coordina y decide el roster activo), `spec-author`, `backend-builder`,
  `frontend-builder`, `migration-writer`, `test-writer`, `code-reviewer`, `security-auditor`, `db-governance-reviewer`, `doc-writer`.
- **Datos / analítica (opt-in):** pipeline `analytics-lead` → `data-ingestor` → `data-cleaner` → `sql-analyst` →
  `stats-analyst` / `ml-engineer` → `viz-specialist` → `insight-reporter`.
- **Investigación (opt-in):** `literature-reviewer` + `academic-writer`.

Aparte, las **juntas de auditoría** (`board-auditor`, `board-conciliator`): agentes nuevos que revisan el producto antes de
entregarlo. Se convocan solo con tu aprobación ([procedimiento](./docs/agents/audit-boards.md)).

Se activan **bajo demanda** (lo decide `lead-architect`), nunca todos por defecto, y cada uno hereda guardrails
universales (anti-sobrediseño, no-asumir, cero-secretos). Detalle: [`docs/agents/README.md`](./docs/agents/README.md).

---

<div align="center">

<sub>Distribuido bajo licencia <a href="https://opensource.org/license/MIT">MIT</a> · Puedes copiar, modificar y reutilizar libremente esta plantilla.</sub><br>
<sub>Hecho por <b>MSc. Nicolás Enrique Valencia Santiago</b> · Enriquecido con <a href="https://github.com/ftuga/helix_asisten">Helix</a>, el agente de IA de <a href="https://github.com/ftuga">ftuga</a>.</sub>

</div>

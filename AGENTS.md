# AGENTS.md — ClearNote_Dev

> **Entrada estándar que los agentes de IA auto-leen.** El **contrato de trabajo** (cómo colaboramos,
> agnóstico de herramienta) vive en **[`README_AGENTS.md`](./README_AGENTS.md)** — léelo **primero**
> (es una página) y de `docs/contrato/` abre solo el tema que tu tarea necesite.
> Este archivo suma solo lo **específico de este proyecto**.

## Los dos principios (rigen todo)

- **💛 «Claridad es Cariño»** es el principio rector: si algo no se entiende a la primera, está sin terminar.
- **🧩 Hipermodularidad** es la forma de construir: piezas pequeñas, de un solo propósito, con su prueba. Archivos de
  200 líneas (tope 250); lo vigila `tests/test_estructura.py`.

Las reglas concretas están en [`principios.md`](./docs/contrato/principios.md). Tres más del contrato que conviene
tener presentes desde el inicio:

- **Antes de cargar datos, diseñar tablas, calcular indicadores, dar accesos, manejar datos personales, entrenar modelos,
  partir módulos, nombrar, o diseñar pantallas, gráficos y mensajes, lee [`docs/estandar/INICIO.md`](./docs/estandar/INICIO.md)**
  y abre solo el tema que te sirva.
- **Un «procede» autoriza una sola etapa**, salvo que el usuario diga expresamente lo contrario.
- **Antes de entregar o cerrar versión, propón una junta de auditoría** ([cuándo y cómo](./docs/contrato/auditorias.md)).

## Qué es este proyecto

Plantilla insignia para **apps full-stack en Python** bajo **Spec-Driven Development (SDD)**.
Ver [`README.md`](./README.md) (qué es / cómo instalar) y [`docs/architecture/`](./docs/architecture/)
(arquitectura + gobernanza de datos).

## Roster de agentes (materialízalo)

Este proyecto declara los agentes que necesita, de forma agnóstica, en **[`docs/agentes/`](./docs/agentes/)**.
Si vas a trabajar con subagentes, **materialízalos a tu formato nativo** siguiendo el protocolo de
`docs/agentes/README.md`: por cada `<id>.yaml`, si ya existe un agente para ese rol en tu harness **pregunta**
(reusar / reemplazar / complementar) antes de crearlo; mapea `tools_allowed` y `model_hint` a lo tuyo. Nunca pises en silencio.

## Reglas específicas al trabajar aquí

- **SDD manda:** nada se construye sin spec. El flujo es **Constitución → Spec → Plan → Tareas → Implementación**.
  `spec/` es **prescriptivo** (lo que DEBE ser verdad); `docs/` es **descriptivo** (cómo y por qué quedó así), salvo
  `docs/contrato/` y `docs/estandar/`, que dan reglas.
- **Gobernanza de datos:** lee `docs/architecture/gobernanza-db.md` + `multi-tenancy.md` **antes** de tocar la DB.
  Las políticas RLS por tabla **nacen en su migración**, no en un archivo suelto.
- ⭐ **Regla de dos aprobadores:** cualquier cambio que **desactive o altere RLS o auditoría** exige **2 revisores humanos**.
- **Claves, accesos y datos personales:** [`docs/estandar/temas/seguridad.md`](./docs/estandar/temas/seguridad.md). **Modelos que
  predicen:** [`docs/estandar/temas/modelos.md`](./docs/estandar/temas/modelos.md).
- **Convenciones de arranque de datos:** al crear una tabla de estado/referencia, preguntar *"¿va bitemporal?"*
  (criterio en el principio 5 de la [constitución](./spec/constitution/01_principles.md));
  modelar la **identidad de los actores** (surrogate `person_id` + documentos versionados) para permitir anonimización.

## Cómo correr (nada se ejecuta por defecto)

- **Entorno:** *Reopen in Container* (VS Code + Dev Containers). `postCreateCommand` prepara `.venv` con **`uv`**.
- **Arranque en un comando (dev):** `./init.sh` → build+up+wait → gobernanza → deps `uv` → migraciones. Idempotente.
- **Gobernanza en prod/CI:** `APP_ENV=prod ./src/database/admin/run-admin.sh` (un solo interruptor `APP_ENV` decide dev/prod; secreto por archivo).
- **Migraciones:** Alembic (`alembic.ini`, `src/database/migrations/`).
- **Ejecución dentro del contenedor** vía `docker exec` (ver [`sesion.md`](./docs/contrato/sesion.md)).

## Stack

Python 3.14 + `uv` · **Polars** (DataFrames) · PostgreSQL 18 + SQLModel / SQLAlchemy 2 / Alembic · Docker Compose.

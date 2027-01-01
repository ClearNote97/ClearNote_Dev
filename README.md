<div align="center">

<img src="./assets/diagrams/banner.svg" alt="ClearNote_Dev — Template for application development (Spec-Driven)" width="100%">

<p>
  <img src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white" alt="Python 3.14">
  <img src="https://img.shields.io/badge/uv-package%20manager-DE5FE9" alt="uv">
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 18">
  <img src="https://img.shields.io/badge/Dev_Container-Docker-2496ED?logo=docker&logoColor=white" alt="Dev Container">
  <img src="https://img.shields.io/badge/Spec--Driven-Development-0A7E8C" alt="SDD">
  <img src="https://img.shields.io/badge/AI_agent-ready-10A37F" alt="AI agent ready">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT">
</p>

<p><em>From spec to code — reproducible, governed full-stack applications in Python.</em></p>

<a href="#-getting-started-quickstart"><b>Quickstart</b></a> &nbsp;·&nbsp; <a href="#-project-structure"><b>Structure</b></a> &nbsp;·&nbsp; <a href="#-ai-agent-roster-docsagents"><b>Agents</b></a> &nbsp;·&nbsp; <a href="./README_AGENTS.md"><b>Working contract</b></a>

</div>

<div align="center">

**English** · [Español](./README.es.md)

</div>

<br>

**Flagship** template to build **full-stack applications in Python** in a reproducible, portable way
(**VS Code + Dev Containers + Docker + `uv`**), following **Spec-Driven Development (SDD)**: design and
documentation guide the code, not the other way around.

Three principles guide it: **"Claridad es Cariño"** (*Clarity is Care*: what you deliver is understood on first read),
**hypermodularity** (small, single-purpose pieces, each with its test) and **"Espera lo mejor y prepárate para lo peor"**
(*Expect the Best, Prepare for the Worst*: the everyday path is easy, and each failure covered is tested by provoking it). They are in
[`principles.md`](./docs/contract/principles.md). How to apply them, with the source of each rule,
is in [`docs/standard/`](./docs/standard/START.md).

> **How do you work with an AI agent in this repo?** The agent enters through **`AGENTS.md`** (which it reads on its own)
> and from there reaches the contract **`README_AGENTS.md`** (tool-agnostic). This file is *what the project is
> and how it is organized*.

---

## 🔄 Workflow

The same path for any application. Each step has its folder and its check; nothing is done until it passes verification. The bottom lane shows **what gets documented** at each step: `spec/` says what must be true and `docs/` explains what was built and why ([folders and documentation](./docs/contract/folders-and-docs.md)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/diagrams/workflow-dark.svg">
  <img alt="Diagram of the template workflow" src="./assets/diagrams/workflow-light.svg" width="100%">
</picture>

---

## ✅ Prerequisites (on the host / WSL)

The whole dev environment lives in containers, so your machine only needs **Docker + Docker Compose v2**
and **VS Code with Dev Containers**. *(No Python/uv on the host — that goes inside the container.)*

| Requirement | Check | If missing |
|---|---|---|
| **WSL 2** (Ubuntu) | `wsl -l -v` (in PowerShell) | `wsl --install -d Ubuntu` |
| **Docker Engine** (in WSL) | `docker --version` | ↓ *Docker in WSL* |
| **Docker Compose v2** | `docker compose version` → `v2.x+` | ↓ *Compose v2* |
| **VS Code + Dev Containers** | extension installed | install `ms-vscode-remote.remote-containers` |
| **git** | `git --version` | `sudo apt-get install -y git` |

> Alternative: **Docker Desktop (Windows)** with WSL integration already includes Docker + Compose v2; in that case skip the two blocks below.

### Docker in WSL (Ubuntu, without Docker Desktop)
```bash
sudo apt-get update && sudo apt-get install -y docker.io
sudo usermod -aG docker "$USER"   # use docker without sudo (reopen the terminal afterwards)
sudo service docker start          # starts the daemon (WSL has no systemd by default)
docker run --rm hello-world        # check
```

### Docker Compose v2 (plugin) — user-space, no sudo
```bash
mkdir -p ~/.docker/cli-plugins
curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
  -o ~/.docker/cli-plugins/docker-compose
chmod +x ~/.docker/cli-plugins/docker-compose
docker compose version             # must answer v2.x+
```
> Alternative with apt: `sudo apt-get install -y docker-compose-v2`.

---

## 🚀 Getting started (Quickstart)

> Requires the **Prerequisites** above (Docker + Compose v2 + Dev Containers).

### 1. Clone the template

**Over HTTPS:**
```bash
git clone https://github.com/ClearNote97/ClearNote_Dev.git
cd ClearNote_Dev
```

**Over SSH:**
```bash
git clone git@github.com:ClearNote97/ClearNote_Dev.git
cd ClearNote_Dev
```

### 2. Delete the template history

This is a **template, not a project**: dropping the git history it comes with is **mandatory**.
```bash
rm -rf .git
```

### 3. Rename the folder

Give it your project's name (replace `my-project`, lowercase-with-hyphens):
```bash
cd ..
mv ClearNote_Dev my-project
cd my-project
```
> 💡 **That name is your `APP_NAME`.** When you _Reopen in Container_, `initializeCommand` takes it automatically
> from the folder name and writes it to `.env` — so the mount (`${APP_NAME}`) and the workspace never diverge.

### 4. Initialize your own repository *(optional)*
```bash
git init -b main
git add .
git commit -m "Initial project based on the ClearNote_Dev template"
```
And, if you want to connect it to a remote:
```bash
git remote add origin https://github.com/your_user/your_repository.git
git push -u origin main
```

### 5. Start it

There is nothing to prepare by hand: `scripts/bootstrap-env.sh` gets `.env` and the DB secret ready before
startup (*Reopen* and `./init.sh` call it). Both paths run `init.sh` (which **autodetects** the context):
build/DB → governance → `uv` deps → migrations → **`smoke-test`**.

- **Dev (recommended) — _Reopen in Container_:** `postCreateCommand` runs **`init.sh` on its own**. The DB is already
  up (through `depends_on`), so it applies governance + deps + migrations. **You don't have to paste anything.**
- **From the host — one command:**
  ```bash
  ./init.sh
  ```

At the end you will see **`✅ ... ready`** and the smoke test summary. You can run both by hand whenever you want:
```bash
bash scripts/bootstrap-env.sh   # .env + DB secret (idempotent)
bash scripts/smoke-test.sh      # health: folder↔APP_NAME, syntax, DB guards, bootstrap, compose
```

**Project names.** `APP_NAME` comes from the **folder name**, and if `DB_NAME`/`DB_USER` are still placeholders
they are derived from it (`<folder>_db`, `<folder>_admin`). The password is generated on its own in
`secrets/db_password.txt` (never committed).

> **Is port 5432 already taken?** Change `DB_HOST_PORT` in `.env`: it is the port on your machine, open only to you
> (`127.0.0.1`). `DB_PORT` is the containers' internal port; leave it alone.

> ⚠️ **If you want other names or your own DB password, set them BEFORE the first `up`.** Postgres names the
> database, the user and the password on its **first** initialization; changing them later requires recreating the volume.
> And if you rename the folder, `smoke-test.sh` warns you (the mount and the workspace would no longer match).

> **`APP_ENV` is the master switch** (`development` by default). In **dev** (devcontainer) `init.sh` runs on its own. In
> **prod**, your orchestrator does the deployment and governance is applied with
> `APP_ENV=prod ./src/database/admin/run-admin.sh` (the secret is read from `/run/secrets/`). See `docs/architecture/db-governance.md`.

> **A project WITHOUT a database?** (e.g. a CLI/tool). A **single switch** in `.env`: leave
> **`COMPOSE_PROFILES=`** empty. The `db` service is not created (compose does not fail with *"no such service"*),
> `app-dev` starts on its own, and `init.sh` **detects there is no DB** and skips governance + migrations. There is nothing
> to comment out in `docker-compose.yml` or `devcontainer.json`. To turn it back on: `COMPOSE_PROFILES=db`.

> **State 0 → N:** in a newborn project, `init.sh` **generates** `pyproject.toml` + `uv.lock` (they pin down the
> reproducible environment: **commit them**). Details in [`new-project.md`](./docs/contract/new-project.md).

---

## 🧭 Philosophy: Spec-Driven Development

**Root invariant:** the *spec* is the **source of truth**; the code is its **implementation**. Nothing is built
without a spec; nothing is "done" until it meets its spec and passes its acceptance criteria. The flow is
**one-way downwards** — if something changes, it comes in through the spec.

**The 5 levels** (each with its approval *gate* before going down to the next):

| # | Level | Answers | Lives in |
|---|---|---|---|
| 1 | **Constitution** | who are we, what is non-negotiable? | `spec/constitution/` |
| 2 | **Specification** | the **WHAT** and the **WHY** (acceptance criteria) | `spec/features/` |
| 3 | **Plan** | the **HOW** (architecture, data model, contracts) | `spec/` |
| 4 | **Tasks** | actionable, testable breakdown | `spec/features/NNN/` |
| 5 | **Implementation** | build + **verify against the spec** | `src/` + `tests/` |

**`spec/` vs `docs/`** — the key distinction:

- **`spec/` = what MUST be true** (prescriptive, comes before the code; the **code** is verified against it).
- **`docs/` = how and why it is so** (descriptive, narrates what was built; the **docs** are corrected against reality).
- If `spec ≠ code` → the code is wrong. If `docs ≠ reality` → the docs are wrong.

---

## 📂 Project structure

```
ClearNote_Dev/
├── spec/                        # 📜 what MUST be true (prescriptive)
│   ├── constitution/            #   Level 1 — the layer that governs everything
│   │   ├── 00_purpose.md        #     why it exists (mission + problem + for whom)
│   │   ├── 01_principles.md     #     the NON-negotiables (Claridad es Cariño, spec-first, test-first, security, hypermodularity, prepared for failure…)
│   │   ├── 02_scope.md          #     what is in and what is NOT
│   │   └── 03_stack.md          #     technical foundation and constraints
│   ├── roadmap.md               #   where it is heading (living plan)
│   ├── contracts/               #   CROSS-CUTTING system contracts (OpenAPI, shared schemas)
│   └── features/                #   Levels 2-4 — one folder per feature
│       └── NNN_name/
│           ├── spec.md          #     Level 2 — the WHAT + acceptance criteria
│           ├── plan.md          #     Level 3 — the HOW
│           └── tasks.md         #     Level 4 — breakdown
│
├── docs/                        # 📖 how and why it is so (descriptive)
│   ├── architecture/            #   the assembled system, narrated (includes the DB schema doc)
│   ├── decisions/               #   ADRs (one file per decision) + consolidated master later on
│   ├── business/                #   domain: glossary, business rules explained
│   ├── contract/                #   🤝 how we work, by topic (the start page is README_AGENTS.md)
│   ├── standard/                #   📐 good practices with their source: START.md → topic → rule (open only what you need)
│   ├── agents/                  #   🤖 agent roster (agnostic spec) → materialized into .claude/ or .opencode · audit boards
│   ├── audit/                   #   security and compliance reviews, and audit board reports
│   └── data-dictionary/         #   master index + 1 file per table (one subfolder per schema)
│
├── src/                         # ⚙️ Level 5 — implementation (meets the spec)
│   ├── backend/                 #   api (entry) · schemas (DTOs) · use_cases (business operation) · services (reusable)
│   ├── database/                #   admin (governance SQL) · app/{models,repositories} · medallion (bronze/silver/gold) · migrations · connection · session
│   ├── frontend/                #   views · components · state · layout · services · visuals
│   ├── analytics/               #   ml · statistics · tracking
│   ├── utils/                   #   generic, portable helpers
│   └── modules/                 #   optional: one folder per business area, when there are two or more
│
├── tests/                       # ✅ verifies the spec
│   ├── backend/ … database/ … frontend/ … analytics/ … utils/   (unit — mirrors src/)
│   ├── acceptance/              #   "acid test" per feature (traces to spec/features/NNN)
│   └── test_structure.py · test_layers.py · test_modules.py · test_standard.py · test_contract.py   (guard size, layers, modules, standard and contract)
│
├── data/                        # 📦 data (contents not committed): seeds · storage/{raw,processed,exports,mlmodels} · tests
├── sandbox/                     # 🔬 explore: experiments (not in git) · notebooks/ (they are)
├── scripts/                     # 🔧 operations: bootstrap-env.sh · smoke-test.sh
├── infra/                       # 🏗️ install and publish
│   ├── db/                      #   Postgres 18 image + pgaudit/pg_cron
│   ├── nginx/                   #   reverse proxy (optional)
│   ├── packaging/               #   distribute the product: package, executable, installer, release notes
│   └── deploy/                  #   server deployment
├── assets/                      # 🎨 the project's visuals: brand · images · icons · fonts · diagrams
├── secrets/                     # 🔐 development secrets (contents in .gitignore)
│
├── .github/workflows/           # 🧪 automated tests on GitHub
├── init.sh                      # 🚀 one command: build+up+wait → governance → deps → migrations → smoke-test
├── docker-compose.yml           # db (own image) + app-dev + optional services, commented out
├── ruff.toml                    # lint and format
├── AGENTS.md · CLAUDE.md        # entry point for AI agents → they point to the contract
└── README_AGENTS.md             # the contract, start page (details in docs/contract/)
```

### The logic in one sentence

**Constitution** governs → **Spec** defines the *what* → **Plan** the *how* → **Tasks** break it down →
**`src/`** implements → **`tests/`** verifies against the criteria → **`docs/`** explains what was built.

### Continuous integration

`.github/workflows/tests.yml` brings the project up with `init.sh` on every `push` to `main` and on every PR: full startup,
health, lint, format and tests, including the isolation tests against a real PostgreSQL.

### A recurring pattern: *granular + master*

Everything that grows in number uses the same shape: **many small, focused files + a master that
indexes them**. It applies to **decisions** (ADRs + master) and to **data dictionaries** (one per table + master index).

### Clean architecture (the journey of a request)

```
Frontend → api/ → schemas/ → use_cases/ → repositories/ → models/ + DB
            (entry)  (validates) (orchestrates)  (persists)    (tables)
                                    ↑
                               services/  (the app's own reusable logic)
```

**Business rules** are enforced in 3 layers: the **model** (rules about the shape of a record) → the
**`use_cases`/`services`** (the real, process rules) → the **DB** (`CHECK`/RLS/triggers, as a safety net).

### `database` ↔ `backend` border (so you never wonder where something goes)

- **`database/`** = *defines and transforms data*: DDL (including the **SQLModel** models, which **are**
  table definitions), migrations, medallion SPs and **loaders** (file→`bronze`, a "stage 0 SP" in Python).
- **`backend/`** = *behavior*: services, use cases, auth, orchestration.
- **Enums with `CHECK`:** the canonical values live in a **pure** `database` module (no SQLModel); the
  **model** uses them in its `CheckConstraint` and `backend` imports them to add behavior. The
  dependency only goes **`backend → database`**, never the other way.

> Rule of thumb: *data in Postgres → `database`; app behavior → `backend`.*

## 🤖 AI agent roster (`docs/agents/`)

Besides the collaboration contract (`README_AGENTS.md`), the template declares **which specialist agents it
needs**, in a **tool-agnostic** way, in [`docs/agents/`](./docs/agents/) — it is *SDD applied to
agents*. The agent in session (Claude Code / Helix **or** OpenCode) **materializes** that spec into its native format
(`.claude/agents/*.md` or `.opencode/agent/*.md`), reusing whatever the harness already provides.

Three families, aligned with the types of work in the [contract](./docs/contract/practices.md):

- **Core (app):** `lead-architect` (coordinates and decides the active roster), `spec-author`, `backend-builder`,
  `frontend-builder`, `migration-writer`, `test-writer`, `code-reviewer`, `security-auditor`, `db-governance-reviewer`, `doc-writer`.
- **Data / analytics (opt-in):** pipeline `analytics-lead` → `data-ingestor` → `data-cleaner` → `sql-analyst` →
  `stats-analyst` / `ml-engineer` → `viz-specialist` → `insight-reporter`.
- **Research (opt-in):** `literature-reviewer` + `academic-writer`.

Separately, the **audit boards** (`board-auditor`, `board-conciliator`): fresh agents that review the product before
it is delivered. They are called only with your approval ([procedure](./docs/agents/audit-boards.md)).

They are activated **on demand** (`lead-architect` decides), never all by default, and each one inherits universal
guardrails (no over-engineering, no assuming, zero secrets). Details: [`docs/agents/README.md`](./docs/agents/README.md).

---

<div align="center">

<sub>Distributed under the <a href="https://opensource.org/license/MIT">MIT</a> license · You may copy, modify and reuse this template freely.</sub><br>
<sub>Made by <b>MSc. Nicolás Enrique Valencia Santiago</b> · Enriched with <a href="https://github.com/ftuga/helix_asisten">Helix</a>, the AI agent by <a href="https://github.com/ftuga">ftuga</a>.</sub>

</div>

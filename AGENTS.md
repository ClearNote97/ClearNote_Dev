# AGENTS.md — ClearNote_Dev

> **Standard entry file that AI agents auto-read.** The **working contract** (how we collaborate,
> tool-agnostic) lives in **[`README_AGENTS.md`](./README_AGENTS.md)** — read it **first**
> (it is one page), and from `docs/contract/` open only the topic your task needs.
> This file adds only what is **specific to this project**.

## The three principles (they govern everything)

- **💛 "Claridad es Cariño"** (*Clarity is Care*) is the guiding principle: if something isn't understood on first read, it is
  unfinished.
- **🧩 Hypermodularity** is the way to build: small pieces, each with a single purpose and its own test. Files of
  200 lines (cap 250); `tests/test_structure.py` watches this.
- **🌤️ "Espera lo mejor y prepárate para lo peor"** (*Expect the Best, Prepare for the Worst*) is for when something fails: the
  everyday path is easy, and each failure covered has a test that provokes it.

The concrete rules are in [`principles.md`](./docs/contract/principles.md). Three more from the contract that are worth
keeping in mind from the start:

- **Before loading data, designing tables, calculating metrics, granting access, handling personal data, training models,
  splitting modules, naming, or designing screens, charts and messages, read [`docs/standard/START.md`](./docs/standard/START.md)**
  and open only the topic that helps you.
- **A "go ahead" authorizes a single stage**, unless the user expressly says otherwise.
- **Before delivering or closing a version, propose an audit board** ([when and how](./docs/contract/audits.md)).

## What this project is

Flagship template for **full-stack apps in Python** under **Spec-Driven Development (SDD)**.
See [`README.md`](./README.md) (what it is / how to install) and [`docs/architecture/`](./docs/architecture/)
(architecture + data governance).

## Agent roster (materialize it)

This project declares the agents it needs, in a tool-agnostic way, in **[`docs/agents/`](./docs/agents/)**.
If you are going to work with subagents, **materialize them into your native format** following the protocol in
`docs/agents/README.md`: for each `<id>.yaml`, if an agent for that role already exists in your harness, **ask**
(reuse / replace / complement) before creating it; map `tools_allowed` and `model_hint` to your own. Never overwrite silently.

## Specific rules when working here

- **SDD rules:** nothing is built without a spec. The flow is **Constitution → Spec → Plan → Tasks → Implementation**.
  `spec/` is **prescriptive** (what MUST be true); `docs/` is **descriptive** (how it ended up and why), except
  `docs/contract/`, `docs/standard/` and `docs/agents/`, which give rules.
- **Data governance:** read `docs/architecture/db-governance.md` + `multi-tenancy.md` **before** touching the DB.
  Each table's RLS policies **are born in its migration**, not in a loose file.
- ⭐ **Two-approver rule:** any change that **disables or alters RLS or auditing** requires **2 human reviewers**.
  GitHub enforces it only after the steps in [`.github/CODEOWNERS`](./.github/CODEOWNERS).
- **Secrets, access and personal data:** [`docs/standard/topics/security.md`](./docs/standard/topics/security.md). **Predictive
  models:** [`docs/standard/topics/predictive-models.md`](./docs/standard/topics/predictive-models.md).
- **Data conventions from the start:** when creating a state/reference table, ask *"is it bitemporal?"*
  (criterion in principle 5 of the [constitution](./spec/constitution/01_principles.md));
  model the **identity of the actors** (surrogate `person_id` + versioned documents) to allow anonymization.

## How to run (nothing runs by default)

- **Environment:** *Reopen in Container* (VS Code + Dev Containers). `postCreateCommand` prepares `.venv` with **`uv`**.
- **One-command start (dev):** `./init.sh` → build+up+wait → governance → `uv` deps → migrations. Idempotent.
- **Governance in prod/CI:** `APP_ENV=prod ./src/database/admin/run-admin.sh` (a single switch, `APP_ENV`, decides dev/prod; secret by file).
- **Migrations:** Alembic (`alembic.ini`, `src/database/migrations/`).
- **Execution inside the container** via `docker exec` (see [`session.md`](./docs/contract/session.md)).

## Stack

Python 3.14 + `uv` · **Polars** (DataFrames) · PostgreSQL 18 + SQLModel / SQLAlchemy 2 / Alembic · Docker Compose.

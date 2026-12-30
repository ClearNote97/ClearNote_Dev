# New project, adopted project or one already running

This is the key difference at the start. **The behavior of `postCreateCommand` (which calls `init.sh`) changes depending on which state you are in.**

## 🟢 State 0 — Newborn project (before the first `uv`)

**How to recognize it:** there is no `uv.lock` or `.venv`. The container has never been built.

> The template is delivered in State 0 **on purpose**, with a **single** source of dependencies depending on the template: the analytics one has `pyproject.toml` (with **groups** that are turned on in `default-groups`); the applications one has `requirements.txt`. What is missing (`uv.lock` and, in the second, `pyproject.toml`) is generated when the container is built. There is no need to create it by hand or "fix" its absence.

**What happens on Reopen in Container (first time):**
- With `pyproject.toml`: `uv lock` → `uv sync` (installs the base and only the groups that are on).
- With only `requirements.txt`: `uv init --no-package --no-workspace .` → removes the default `main.py` → `uv add -r requirements.txt`.
- **Result:** you end up with `pyproject.toml` and `uv.lock`. **This is a change that must be committed** (it consolidates the reproducible environment).

**What we do together in this first session:**
1. Define the **concrete goal** of the project (what it ingests, what it produces).
2. **A serious conversation about the stack.** Python-first is the starting point, but **it is not assumed**: we settle the
   *starting questions* (type of interface and framework; only Python, or other languages at some edge?; DB/ORM;
   analytics; API; deployment). In SDD apps the questions live in `spec/constitution/03_stack.md` and are recorded there;
   in data templates, the SQL/no-SQL axis ([type of work](./practices.md)). *(Optional: to run the questioning you can use a
   requirements-interview skill from your tool.)*
3. Fill in `.env` with the real credentials (it is never versioned; it is already in `.gitignore`).
4. Confirm the folder convention ([folders](./folders-and-docs.md)): `sandbox/`, `tests/`, `output/` with their `README.md`, and `sandbox/*` ignored except its README and `sandbox/notebooks/`.
5. (Optional, depending on the agent) Set up the **project memory** (context that persists between sessions) — e.g. in **[Helix](https://github.com/ftuga/helix_asisten)**, with `/helix-analiza`.
6. Commit the newly generated `pyproject.toml` + `uv.lock`.

## 🟠 Adopting the template on a project that already exists

It is not adapted in place. The original project is kept **intact** in `docs/legacy/` (or left in its repo and
referenced): it is the **baseline** against which every improvement is measured. It is brought into the template's
structure by stages, and each stage is compared with what the original produced (same numbers, same outputs) before
accepting it. If the project already has git, **`.git` is not deleted**: the history is kept. And before pinning the
Python version, check that the project's dependencies have *wheels* for it.

## 🔵 State N — Following sessions (already working)

**How to recognize it:** `pyproject.toml` **and** `uv.lock` already exist. The `.env`, `tests/`, `sandbox/` and the agent's memory are already there.

**What happens on Reopen in Container:**
- `postCreateCommand` sees `uv.lock` and runs `uv sync --locked` → an **identical, reproducible** environment, fast, without regenerating anything.

**What we do together:**
1. You start the container; I detect it with `docker ps`.
2. We pick up the context (the agent loads the project memory; if there are new commits, I warn you — [session](./session.md), step 4).
3. Normal work: I edit on the host → verify with `docker exec` in `sandbox/` + `tests/` → only what has been checked moves to `output/` or to the real code.

> **Rule:** if `uv.lock` ever changes (we add/update dependencies), that change **is committed**. The lockfile is the guarantee of reproducibility.

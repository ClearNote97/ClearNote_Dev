<!--
====================================================================
 01 — PRINCIPLES  ·  Level 1 (Constitution)
--------------------------------------------------------------------
 FIXED CONTENT of ClearNote_Dev: these principles govern EVERY
 project born from this template. They are touched rarely and with intent;
 changing them is changing the doctrine, not configuring a project.
 If a principle clashes with a specific project, document the
 exception in an ADR (docs/decisions/); do not delete the principle.
====================================================================
-->

# 01 — Principles (the non-negotiable)

These are the principles that **are not negotiated** for the convenience of a delivery. When in doubt
about how to act, decide in favor of these principles. The order is the priority: if two
principles clash, the higher one wins.

## Guiding principle: "Claridad es Cariño" (*Clarity is Care*)

Making things clear is a way of caring for the people who use them. All the other principles point here: **if something is not
understood on first read, it is unfinished**. It decides design ties; it does not authorize skipping any principle.

- Each screen answers **what is happening, why, and what do I do now**, with the conclusion first.
- No figure on its own, no unexplained term, and **one** suggested action, not ten.
- Every error says **what happened, what was kept and what to do**, next to what failed and without blaming. Nothing fails silently.
- Security is barely noticed: if a control makes daily work tedious, the control is **redesigned** (not removed).
- **Each spec includes at least one acceptance criterion that checks this principle**, and fills in its
  **Honesty** section: what the person cannot check, and how the product proves it to them.

The full rules, for any type of product, are in [`docs/contract/principles.md`](../../docs/contract/principles.md). How they apply to
screens, buttons, waits and names is in [`docs/standard/`](../../docs/standard/START.md), which details this constitution and never
overrules it.

## 1. Spec-first (the spec rules)

Nothing is built until what **must be true** exists. The flow is
`Constitution → Spec → Plan → Tasks → Implementation`, and the hierarchy of truth is
`Constitution > Feature spec > Plan/Contracts > Tasks > Code`.

- **`spec/` is prescriptive** (what must be true); **`docs/` is descriptive** (how and why it ended up like this).
  They fail differently: if the code ≠ spec, **the code is wrong**; if the docs ≠ reality, **the docs are wrong**.
- No code is started for a feature without its `spec.md` (what + acceptance criteria).

## 2. Test-first (the gate)

Nothing is accepted as good without going through `tests/`. Verification is the border between "I tried" and "it works".

- Every **bug** that is fixed gets **first** a test that reproduces it, and then the fix.
- Minimum coverage per unit: **happy path + edge cases + empty state**.
- The **acceptance** tests (`tests/acceptance/`) validate the feature against its `spec.md`.

## 3. Reproducibility (nothing "works on my machine")

The environment is part of the deliverable. Anyone —human or agent— must be able to start it and reproduce it.

- Work happens **inside the container** (Docker + Dev Containers); `uv.lock` **is versioned**.
- Schema changes are made with **Alembic migrations**, never by hand on the DB.
- Determinism: no random data and no absolute paths in the code.

## 4. Security by default

The safe option is the one that comes built in; relaxing it is an explicit, traceable decision.

- **Zero credentials in the repo.** Secrets by file (`*_FILE` / Docker secrets); `.env` in `.gitignore`;
  placeholders in `.env.example`. A secret that was exposed **is changed**; deleting it is not enough
  ([CB-023](../../docs/standard/rules/CB-023.md)).
- **Least privilege** in the database: narrow roles, `REVOKE public`, active RLS (see `docs/architecture/db-governance.md`).
- ⭐ **Two-approver rule:** any change that **disables or alters RLS or audit** requires
  **two human reviewers**. There is no single-person shortcut. GitHub enforces it only after you turn it on:
  the steps are in [`.github/CODEOWNERS`](../../.github/CODEOWNERS).
- **In the product, what is irreversible is confirmed** and says exactly what will be lost. What can be undone does not ask:
  it is done and offers "Undo" or a trash bin, because a question that always appears gets accepted without reading
  ([CB-011](../../docs/standard/rules/CB-011.md)).
- **The agent does always ask for permission** before deleting, publishing or writing outside the project
  ([contract](../../README_AGENTS.md)).
- Test/debug endpoints do not reach production, and real people's data does not reach the tests
  ([CB-025](../../docs/standard/rules/CB-025.md)).

## 5. Explicit data governance

Data is not "just stored": each table declares its nature when it is created.

- When you create a state/reference table, you decide and document: **bitemporal?**, **PII?**
  (omit/mask/hash treatment), **tenant-scoped (RLS)?**.
- Before "how is this personal data treated?" comes **"do we need to store it?"**: without a purpose, it does not get in; with
  one, you state when it is deleted ([CB-024](../../docs/standard/rules/CB-024.md)).
- Every table says **what each row represents** before its columns are chosen ([CB-018](../../docs/standard/rules/CB-018.md)).
- **How to answer "bitemporal?":** history is kept when the change is real and someone will ask about the past; a
  mistake is just corrected ([CB-019](../../docs/standard/rules/CB-019.md)). It is bitemporal if it also matters to know what
  the system said at each moment.
- The **identity of the actors** is modeled with a surrogate (`person_id`) + versioned documents, to allow anonymization.
- The **audit** covers all layers with suitable granularity (row / job / bitemporal for governance).

## 6. Documentation as part of the work (not an extra)

A change is not finished until your future self, and any agent in a new session, can understand it.

- The **README of each folder** explains why it exists; it is kept alive.
- The **data dictionary** (`docs/data-dictionary/`) is updated when the schema changes.
- **Non-trivial decisions** are recorded as ADRs (`docs/decisions/`).

## 7. Simplicity — no over-engineering

Complexity always has a cost; add it only when the problem demands it, not "just in case".

- The optional parts of the stack (frameworks, orchestrators) are **activated when they are needed**, not before.
- **One** framework per role (one UI, one ORM). Do not mix engines that compete (see `03_stack`).
- Prefer the explicit and readable over the clever.
- **Start together and split later:** another service, database or repository requires a written reason
  ([CB-003](../../docs/standard/rules/CB-003.md)).
- **Anti-stall:** if complexity grows without solving the problem (2+ failed attempts), **stop and rethink** from
  another perspective, or ask for a conversation. Piling up complexity is not progress.

## 8. Hypermodularity

Each piece does **one** thing, is read in one sitting, is tested alone and is changed without dragging the others along. The
structure of `src/` **is not decorative: it is a set of boundaries.**

- **Size:** files of **200 lines** at most (hard cap 250, at most 10% of them above 200); classes of 150;
  `app.py` only starts the app (about 40). `tests/test_structure.py` enforces it.
- **Respect the layers of `src/`:** backend (`api` → `use_cases` → `services`), frontend
  (`components`/`views`/`state`), database (`models`/`repositories`). They do not cross.
- **Pure core, with ports and adapters:** the business logic does not import the UI, the API or the database.
  Changing the UI framework or the data engine must touch **one zone, not everything**. That decoupling is what makes
  the *open* Python-first approach viable (see `03_stack`).
- **Couple by contract** (schemas, `services`), never by reaching "inside" another module. Collaborators, not inheritance.
- `tests/test_layers.py` watches the direction of the layers.
- **Several business areas:** with two or more that change separately, each one is a module in `src/modules/` with the same
  layers, and it uses from another only what that one publishes ([when and how](../../src/modules/README.md)).
- **Split by responsibility, not by lines,** and only if the whole ends up simpler
  ([modules and boundaries](../../docs/standard/topics/modules.md)). Going over 200 is an alarm to review. It coexists with
  principle 7: more files yes, more abstractions no.

## 9. "Espera lo mejor y prepárate para lo peor" (*Expect the Best, Prepare for the Worst*)

The everyday path is easy, and what is serious already has an answer **before** it happens.

- **Each spec says what can go wrong:** what is likely and what is serious, what happens then, and what is **not** covered.
- **One failure does not bring down the rest:** every outside call (database, API, file) has a time limit, and what was
  already fine is kept.
- **What cannot be undone is prevented;** when in doubt, the option that protects (principle 4).
- **What is partial is not published as official:** the load stops ([CB-015](../../docs/standard/rules/CB-015.md)).
- **If it has not been provoked, it is not solved:** each failure covered has a test that causes it (principle 2).
- It coexists with principle 7: we prepare for what is likely or serious, not for everything imaginable.

---

> These principles are the permanent "how". The "what" (00_purpose), the "how far" (02_scope)
> and the "with what" (03_stack) are read in their light.

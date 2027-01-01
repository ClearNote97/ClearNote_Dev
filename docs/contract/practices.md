# Practices by type of work

## The two context axes (type of work · SQL or not)

Before working, I (the agent) place myself with **two independent axes**. This is **starting context**, not a change of engine: the way I operate is the same; what changes is that **I come in knowing where I stand**.

**Axis 1 — Type of work.** Defines *where I put the weight* (see "Emphasis by type of work", below):

| Family | Includes |
|---|---|
| **Application development** | Apps, systems, product code |
| **Data work** | Analytics · Data Science · Academic Research |

> The three kinds of data work share the **same base**. **Academic research** is a **flag** on top of "data work": it turns on an extra layer of rigor (source traceability, hallucination control, literature review) and brings in the article's `docs/` substructure ([documentation](./folders-and-docs.md)). It is not a third type.

**Axis 2 — SQL or not?** Independent of the first. Some templates are meant to **connect to SQL databases** and some are **not**. I detect it from the **groups that are on** in `pyproject.toml` (`default-groups` with `mssql`, `postgres` or `oracle`) or, if the project doesn't use groups, from its folders and the `PG_`/`MSSQL_` prefixes in `.env`; if in doubt, **I ask you**. If the project is SQL, the [SQL](./sql.md) topic applies.

## Best practices

Those for modules, language, screens, messages, data flows, metrics, security and models are in
[`docs/standard/`](../standard/START.md); here, those for reading data, testing and operation.

### Cross-cutting (they apply to EVERY type of work)

- **Reproducibility** — a universal standard, not only for data: versioned `uv.lock`, fixed seeds, deterministic environment. If `uv.lock` changes, it is committed.
- **Tests** — ALWAYS essential for rigor, in every type of work. Every fixed bug has a **test that reproduces it before the fix**; cover happy path + edge case + empty case, and **provoke each failure the piece says it covers** ([third principle](./principles.md)).
- **A fix is tested with the hard case.** Before calling it done: does this test fail with the old code? And with a
  shorter, larger or stranger input? If a fix breaks an old test, read the test against what was
  agreed before touching the code: sometimes the test is the one that is wrong.
- **Deterministic runs.** The **cutoff date comes in as a parameter**, never `now()`/`today()`, and is stamped
  on the deliverable and on the run report: running the same cutoff twice gives the same result. Careful: the
  container lives in **UTC**; a business date is calculated in the business time zone.
- **Identifiers are text.** They are read with `dtype=str` and never go through `astype(int)` (leading zeros are
  lost and `.0` appears when there are empty values). A composite key is built in **one single place**,
  idempotently (building it twice does not add the prefix again).
- **Dates and decimals are read with their declared format** (`%d/%m/%Y`, decimal comma), never guessed:
  `03/04/2026` can come out as April 3 or as March 4 with no error. What does not convert **fails**; losing
  values is an explicit decision and is counted.
- **Inputs change without warning.** When reading, the schema is validated and the **exact list** of missing columns
  is reported; the sheet is recognized by its columns, not only by its name; the encoding is explicit (`utf-8` →
  `utf-8-sig` → `cp1252`). Before calling a source ready, a **pilot with a real file**: "it loaded with no error"
  with 0 rows or 0 mapped columns is a red flag.
- **Measure before building.** A hypothesis (a number from a PDF, a queue "we will need") is checked with real
  data before turning it into code.
- **Authorization — in the service, not only in the UI.** Hiding buttons by role is UX, not security: the guard that validates the role lives in the **service** (defense in depth, UI hides + service validates). And never allow the **last active admin** to be deactivated or demoted (anti-lockout: it would leave you out of the administration module).

### Emphasis by type of work (context only: *where I put the weight*)

| Branch | Specific emphasis | Typical deliverable |
|---|---|---|
| **App development** | Clean architecture, `code-review` before calling it complete, security in auth/endpoints | Product code |
| **Data work** (analytics/DS) | `sandbox→tests→output` gate, data provenance, SQL standard when it applies ([SQL](./sql.md)) | Dataset / report / figures in `output/` |
| **+ Research flag** | On top of data: rigor in citations and source traceability, literature review, manuscript in `docs/`, and a layer of skills specific to this emphasis (hallucination control) | Paper in `output/`, manuscript in `docs/` |

> **I don't list specific agents or skills here**: I use them as they are needed. The contract must be stable and readable, not a catalog that ages. The detail lives in the project agent's memory.

## Hygiene (each rule was born from a real incident)

- **A gate does not hide its exit code.** With a pipe (`pytest | tail`) use `set -o pipefail`, or run the gate
  without a pipe: `test | tail && git commit` once committed a red test.
- **Add to the commit by path** (`git add <path>`), not a blind `git add -A`. With more than one agent in the same
  tree, no `git stash` (they overwrite each other): each one in its own `git worktree`.
- **Nothing is deleted at the origin without a verified copy.** Cloud, email, a source: first the copy somewhere else,
  verified by hash; then the deletion. Also in the manual steps I ask you to do.
- **Atomic writes.** The new version is written separately and replaces the previous one at the end; the previous
  result is never destroyed before the new one is complete.
- **Copied contracts are excluded from the formatter.** `ruff format` also reformats the code blocks in
  `.md` files: `README_AGENTS.md` and `docs/contract/` go in `extend-exclude` so they stay identical in all projects.
- **Binaries pinned to the current security release** (not the one remembered from memory) and verified with their
  official checksum. The `ARG` is named `PIN_<TOOL>_VERSION`: several tools read variables with their
  own prefix (`RCLONE_*`, `AWS_*`) as options and the build breaks.

# Folders and documentation

## Folder convention: protect the deliverable

The convention **depends on the type of work** (Axis 1 of [practices](./practices.md)). Two variants, one principle: **separate rough exploration from what is verified, and protect the deliverable.**

### Variant A — Data work (analytics / DS / research)

```
sandbox/    → disposable experiments. Its CONTENT is not versioned; here you can break things without fear.
              Exception: sandbox/notebooks/, the exploration worth keeping.
tests/      → formal verification (pytest): happy path + edge + empty case. The gate.
output/     → ONLY final results, already verified. The real deliverable.
```
**Flow:** `sandbox/` → `tests/` → `output/`. Nothing reaches `output/` without passing the gate.

### Variant B — Application development (Spec-Driven Development)

```
spec/       → what MUST be true (constitution, features, plan, contracts). Prescriptive.
src/        → the implementation (clean architecture).
tests/      → verification: unit (mirrors src) + acceptance (per feature, against the spec).
docs/       → how and why what was built is the way it is. Descriptive.
sandbox/    → explore: loose experiments and sandbox/notebooks/.
infra/      → install and publish: images, proxy and the items below.
  packaging/  → distribute the product (package, executable, installer). Deleted if it doesn't apply.
  deploy/     → deploy to a server (production compose, proxy). Deleted if it doesn't apply.
```
**Several business areas in one software:** if there are two or more that change separately, each one goes in
`src/modules/<module>/`, which repeats the skeleton of `src/` with the same names and only the folders it uses. The database
stays single and outside. With one area, `src/` is enough.

**No `output/`:** the deliverable is the code / the running app. Analytics outputs go to their own home
(the `gold` DB, `data/storage/`), **never** to a single folder or inside `src/`.

**Universal in both variants:** `tests/` always, `docs/` always, with `docs/contract/` and `docs/standard/`
(identical copies in all projects) and `docs/agents/` (the agents this one uses): they are the only part of `docs/` that gives rules instead of describing; `assets/` for everything visual in the project
(brand, images, icons, fonts, diagrams), a `README.md` per folder, and the placeholder pattern. Packaging
outputs (`build/`, `dist/`) are never versioned.

### The structure travels; the content depends on its sensitivity

The **folders** exist from the birth of the repo (so the structure travels with the template), even if they are empty. Each folder has a **`README.md`** with a **double role**: it holds the folder in git (git does not version empty folders) **and** documents it in 2–3 lines (a mini-README that explains *why it exists*). We don't use `.gitkeep` (it is hidden and by convention empty).

**A new folder at the root has to earn its place:** first, look for the topic it belongs to and put it there. The root is the
first thing people see; with few folders it is understood at a glance.

In `sandbox/`, we ignore the **content** but keep its `README.md` and the notebooks. In `.gitignore`:

```gitignore
sandbox/*
!sandbox/README.md
!sandbox/notebooks/
```

This way the **folder and its explanation travel** with the template, but **experiment clutter is never committed**. `tests/` and `output/` are versioned in full.

## Documentation standard (four layers)

Documentation must be **easy to understand for your future selves and for me in new sessions**. That is why each piece has a **clear owner and audience**:

| Layer | File(s) | What it contains | Audience |
|---|---|---|---|
| **1. How we work** | `README_AGENTS.md`, `docs/contract/` and `docs/standard/` | The agent ⇄ you contract (start page and topics) and the good practices in detail. Generic, the same in every repo | You + me |
| **2. What the project is** | `README.md` (root) | Goal, what it ingests/produces, how to run it, stack (unique per repo) — **living document** | Everyone |
| **3. Why it was decided** | Decision log in `docs/` | Non-trivial design decisions + their *why* | You + me (future) |
| **4. What each folder does** | `README.md` per folder | The mini-READMEs described above | Whoever enters the folder |

**Rules of the standard:**

- **`README_AGENTS.md` and `README.md` are separate documents** (one is *how we work*, the other *what this project is*). They are not merged.
- **Discovery by the agent:** the contract (`README_AGENTS.md`) is the **source of truth**. Agents find it through **`AGENTS.md`**
  (standard entry file they auto-read: it points to the contract + holds what is specific to the project) and **`CLAUDE.md`** (thin pointer → `AGENTS.md`, for Claude Code).
- **The project `README.md` is a LIVING document.** In the template it has a **baseline** (installation + technical specifications), meant for whoever clones the repo. Once the project's requirement is **planned**, that baseline **is not extended: it is removed and the `README.md` is rewritten from scratch** as the project's real README (goal, what it ingests/produces, how to run it). From then on **it is updated as the work moves forward**.
- **Single source of truth for decisions = a human-readable file in `docs/`.** The decision log lives **there**, in order, so a human can read it. The agent's memory (e.g. `.claude/memory/` in Claude Code) **points to that file**, it does not keep a diverging copy. They are kept in sync; **`docs/` takes precedence**.
- **The full documentation set goes in ALL templates**, not only in the largest ones.

### `docs/` when it is academic research

With the research flag on ([type of work](./practices.md)), **everything written for the article** lives in `docs/`: the manuscript (source), the references/bibliography, reading notes, literature review. This substructure **does not exist up front**: it appears only when I define that it is research.

### Process ↔ deliverable (where each thing lives)

`docs/` answers *"how and why?"* (knowledge in progress, iterative, readable). `output/` answers *"what is the final, verified deliverable?"*.

| Item | Where | Why |
|---|---|---|
| Manuscript (source), bibliography, reading notes | **`docs/`** | Living writing, edited a thousand times |
| Final compiled paper (PDF), final figures/tables | **`output/`** | Closed deliverable that passed review |
| Presentations (the exported deck you show) | **`output/presentations/`** | Communication deliverable; the source can live in `docs/presentations/` while it is being put together |

> **The `output/` *gate* also applies to writing and visuals — but it is verified differently.** For **computational** deliverables, the gate is a test (pytest, `df.shape`). For **written or visual** deliverables (paper, presentation), the gate is **your review and approval**. Same principle in both: *nothing reaches `output/` unverified*.

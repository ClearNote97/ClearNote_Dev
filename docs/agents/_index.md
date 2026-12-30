# Agent roster — master index

Roster this project needs. The *how* of the format and the materialization is in [`README.md`](./README.md).

## Coordination / coherence

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`lead-architect`](./lead-architect.yaml) | Guards the coherence of the whole: nothing contradicts itself and everything traces to the spec. Closing gate. | `frontier` | read, grep, glob |

## Specify · build · verify (SDD cycle)

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`spec-author`](./spec-author.yaml) | Write/refine the `spec.md` · `plan.md` · `tasks.md` of a feature. | `frontier` | read, grep, glob, write, edit |
| [`backend-builder`](./backend-builder.yaml) | Implement API/services/use_cases from the plan. | `balanced` | read, grep, glob, edit, write, bash |
| [`frontend-builder`](./frontend-builder.yaml) | Build the UI (framework chosen in `03_stack`): views, components, state. | `balanced` | read, grep, glob, edit, write |
| [`migration-writer`](./migration-writer.yaml) | Alembic migrations from model changes, governance-aware. | `balanced` | read, grep, edit, write, bash |
| [`test-writer`](./test-writer.yaml) | Unit + acceptance tests (test-first), against the spec. | `balanced` | read, grep, glob, write, edit, bash |

## Review / quality / security

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`code-reviewer`](./code-reviewer.yaml) | Quality, bugs, performance — pre-close gate. | `balanced` | read, grep, glob |
| [`security-auditor`](./security-auditor.yaml) | Auth, endpoints, OWASP, secrets. | `frontier` | read, grep, glob |
| [`db-governance-reviewer`](./db-governance-reviewer.yaml) | Review (read-only) `admin/*.sql`, RLS and audit; two-approver rule. | `balanced` | read, grep, glob |

## Audit boards (convened with your approval)

Procedure: [`audit-boards.md`](./audit-boards.md).

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`board-auditor`](./board-auditor.yaml) | Reviews finished work through a single lens, without having taken part. | `frontier` | read, grep, glob, bash, write |
| [`board-conciliator`](./board-conciliator.yaml) | Verifies, orders and synthesizes what the board found. | `frontier` | read, grep, glob, bash, write |

## Documentation

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`doc-writer`](./doc-writer.yaml) | Keep `docs/` and `data-dictionary/` in sync with the code. | `balanced` | read, grep, glob, edit, write |

## Data / analytics family (opt-in) — pipeline in phases

`analytics-lead` coordinates; a specialist does each phase. Flow: **ingestion → cleaning → query → stats/ML → visualization → report.**

| Agent | Phase / role | `model_hint` | Tools |
|---|---|---|---|
| [`analytics-lead`](./analytics-lead.yaml) | Coordinates the pipeline and frames the analytical question. | `frontier` | read, grep, glob |
| [`data-ingestor`](./data-ingestor.yaml) | Acquires data into the raw layer (raw/bronze, immutable). | `balanced` | read, grep, glob, edit, write, bash, web |
| [`data-cleaner`](./data-cleaner.yaml) | Cleans/normalizes/validates (Polars; `src/utils`). | `balanced` | read, grep, glob, edit, write, bash |
| [`sql-analyst`](./sql-analyst.yaml) | Writes and optimizes SQL (queries, datasets/views). | `balanced` | read, grep, glob, edit, write, bash |
| [`stats-analyst`](./stats-analyst.yaml) | EDA, metrics and statistical tests, with rigor. | `frontier` | read, grep, glob, edit, write, bash |
| [`ml-engineer`](./ml-engineer.yaml) | Reproducible ML modeling, no leakage. | `frontier` | read, grep, glob, edit, write, bash |
| [`viz-specialist`](./viz-specialist.yaml) | Clear, accessible and honest analytical visuals. | `balanced` | read, grep, glob, edit, write, bash |
| [`insight-reporter`](./insight-reporter.yaml) | Translates results into actionable findings (business). | `balanced` | read, grep, glob, write, edit |

## Academic research (opt-in)

| Agent | Purpose | `model_hint` | Tools |
|---|---|---|---|
| [`literature-reviewer`](./literature-reviewer.yaml) | Search for, read and synthesize sources with traceable citations. | `frontier` | read, grep, glob, web |
| [`academic-writer`](./academic-writer.yaml) | Write the manuscript and the research in `docs/`. | `frontier` | read, grep, glob, write, edit |

> Activate these two families only when the project does **analytics/data** or **research**
> (research flag, in `docs/contract/practices.md`). The rest of the roster applies to any app.
> They are the ones that will carry the most weight when **propagating** to the data template (`ClearNote_Py_DA`).

---

> **Generic roles declared on purpose** (`code-reviewer`, `security-auditor`): a bare harness (e.g.
> OpenCode) does not include them, so the spec does, to be **portable**. If your harness **already** has an
> equivalent one (e.g. Helix), the protocol's **conflict rule** reuses it instead of duplicating it.

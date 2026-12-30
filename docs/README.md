# docs/ — How it is and why (descriptive)

Documents the **reality that was built**. If `docs/` does not match the code, **the docs are wrong**
(the opposite of `spec/`). The README is a living document.

**The exception:** `contract/`, `standard/` and `agents/` give rules; they do not describe. The first two are identical
copies in every template; the third is specific to each one.

| Folder | Contains |
|---|---|
| `architecture/` | System design and **data governance** (roles, RLS, audit, multi-tenancy). |
| `data-dictionary/` | Data dictionary: what each table/column means, by schema, and how each **metric (KPI)** is defined. |
| `decisions/` | ADRs (Architecture Decision Records): non-trivial decisions and the reasons for them. |
| `business/` | Business context: rules, domain glossary, stakeholders. |
| `contract/` | How we work, by topic. The start page is [`README_AGENTS.md`](../README_AGENTS.md). |
| `standard/` | Good practices with their source. Enter through [`START.md`](./standard/START.md). |
| `agents/` | The AI agents the project uses and the audit boards. See its [`README.md`](./agents/README.md). |
| `audit/` | Audit/compliance notes, evidence and reports from the **audit boards**. |

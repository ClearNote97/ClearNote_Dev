# spec/ — What MUST be true (prescriptive)

The **system contract**. If the code does not match what is declared here, **the code is wrong**.
It follows the SDD flow: **Constitution → Spec → Plan → Tasks**.

| Folder / file | SDD level | What it contains |
|---|---|---|
| `constitution/` | 1 | Immutable principles of the project (purpose, principles, scope, stack). |
| `roadmap.md` | — | What gets built and in what order (per project; it is **not** constitution). |
| `features/` | 2–4 | One folder per feature: `spec.md` (what), `plan.md` (how), `tasks.md` (steps). |
| `contracts/` | — | **Cross-cutting** contracts: OpenAPI, shared schemas, events. |

> **Who rules:** the constitution and the spec. [`docs/contract/`](../docs/contract/README.md) and
> [`docs/standard/`](../docs/standard/START.md) say how to work and how to fulfill them; if they clash, `spec/` wins.
>
> `docs/` answers *how and why it ended up like this*; `spec/` answers *what must be true*. **They fail differently.**

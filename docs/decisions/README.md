# docs/decisions — ADRs (Architecture Decision Records)

One file per non-trivial decision: `NNNN-short-title.md`. Minimum format:

```
# ADR-0001: <title>
- Status: proposed | accepted | replaced by ADR-XXXX
- Context: which problem/forces motivate the decision
- Decision: what was decided
- What we don't do: options discarded and why (reopening them requires new evidence)
- Consequences: what is gained, what is paid and which texts must be updated (help, README, messages)
```

> An **exception to the [standard](../standard/START.md)** is also a decision: cite the rule code (`CB-NNN`).

> The template's own governance decisions are in
> [`db-governance.md`](../architecture/db-governance.md). [`ADR-0001`](./0001-optional-modules.md) also comes with it: it
> explains the optional modules of `src/`. Your project's go here, from `0002` on.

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

> Governance decisions that are already closed are described in `docs/architecture/db-governance.md`;
> turn them into ADRs here when formal traceability is useful.

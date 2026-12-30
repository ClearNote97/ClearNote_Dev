# Plan — Feature 000 (example)

> The **HOW**. It must be possible to read it and carry it out without guessing. Link to the `spec.md`.

## Architecture
_Is the business rule **simple** or **complicated**, and why? The layers and the tests depend on that
([CB-005](../../../docs/standard/rules/CB-005.md))._

_Components touched (frontend / backend / database / analytics) and how they connect._

## Data model
- New/modified tables: …
- Bitemporal? RLS (tenant)? Audited? → link to `docs/architecture/db-governance.md`.
- Planned Alembic migration: …

## Contracts
_Endpoints / schemas / events. If it is cross-cutting, it also goes in `spec/contracts/`._

## Standard
_Topics from [`docs/standard/`](../../../docs/standard/START.md) that apply, and the exceptions with their reason, e.g. "CB-010: two
sheets, because…"._

## Test strategy
- Unit (mirrors `src/`): …
- Acceptance (against the `spec.md`): `tests/acceptance/…`

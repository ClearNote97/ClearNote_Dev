<!--
====================================================================
 02 — SCOPE  ·  Level 1 (Constitution)
--------------------------------------------------------------------
 THIS FILE IS PER PROJECT. Scaffold: answer each section and delete
 the guides (> …) and the commented example.
 The scope is the boundary of the purpose (00). The most valuable thing here is NOT
 what goes in, but what you decide to leave OUT on purpose.
====================================================================
-->

# 02 — Scope

## In scope

> The capabilities that this project **does** cover. Concrete verbs, not vague areas.
> Each one should be able to become a feature later (`spec/features/NNN_...`).

- _(Capability 1.)_
- _(Capability 2.)_

## Out of scope — explicit

> What we **deliberately do NOT** do, even if it seems close. This list avoids *scope creep*
> and future arguments ("weren't we going to…?"). If something is "maybe later", it goes here, not in In scope.

- _(Non-goal 1 — and why it stays out.)_
- _(Non-goal 2.)_

<!--
EXAMPLE (fictional, delete):
 In:   shipment registration, cost calculation per route, live status panel.
 Out:  electronic invoicing (another system does it), native mobile app (v1 is web),
       automatic route optimization (future phase, not now).
-->

## Assumptions

> What we take as true for the project to make sense. If an assumption falls, the scope changes.

- _(Assumption 1.)_

## Constraints

> Non-technical limits that bound the project: budget, deadlines, regulation, data privacy,
> mandatory integrations. (The **technical** constraints go in `03_stack`.)

- _(Constraint 1.)_

## System boundaries

> Which **external systems** it integrates with and who owns which data. It marks where our
> responsibility ends. Useful for defining cross-cutting contracts (`spec/contracts/`).

- _(Integration / boundary 1.)_

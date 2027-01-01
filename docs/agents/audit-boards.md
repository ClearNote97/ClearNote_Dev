# Audit boards — procedure

How a board is convened, run and applied. The when and the why are in [`audits.md`](../contract/audits.md).
The roles are materialized from [`board-auditor.yaml`](./board-auditor.yaml) and
[`board-conciliator.yaml`](./board-conciliator.yaml): the same role, with a different lens each time.

## The two boards

| Board | Lenses (one expert for each) |
|---|---|
| **Backend** (how it is made) | Logic, and what happens when something fails · Efficiency · Security and privacy · What it delivers · **"Claridad es Cariño"** (*Clarity is Care*) |
| **Frontend** (what the person receives) | Interaction logic · Efficiency · Visual style · Accessibility and first use · **Claridad es Cariño** |

A lens that does not apply is left out, and the report says which one and why. In the next audit it is a good idea to change
some of them: new angles find what the usual ones do not see.

## Before convening

1. **What is audited** is fixed (commit or version) and nobody changes it while the audit lasts.
2. The **constraints** are gathered: the decisions in force (ADRs in `docs/decisions/`) and everything already ruled out. They go in every assignment.
   So does the topic of `docs/standard/` that helps each lens, to cite the rule (CB-NNN) and not an opinion.
3. The **pending items** from the previous audit are gathered, to say which ones were resolved.
4. You are shown the scope, the lenses and how many agents there are. **It starts with your "go ahead".**

## How it runs

| Step | What happens | Rule |
|---|---|---|
| 1. Independent | Each expert reviews alone and writes their report in a file | New agents, without reading the others |
| 2. Debate | Each one reads their board and confirms, corrects or withdraws | It is compared with step 1: no finding is lost without saying so. If two are merged, whoever receives it confirms |
| 3. Truth | The first conciliator checks every finding against the code or the data, and reproduces the three most severe ones | Mark: confirmed, partly true or refuted |
| 4. Value | The second one orders by what the person using the product feels | First what is false today; new controls, last |
| 5. Doctrine | The third one reviews against the three principles and your decisions, and writes the synthesis | Keeps the citations to decisions |

**Rules that prevent the known mistakes**

- **Several people agreeing confirms the fact, not its severity.** Severity only goes up with a new check.
- Whoever recommends something contrary to a decision in force cites it and brings new evidence.
- Each finding states where it is, how to reproduce it and what happens to the person. Without that it is an opinion, and the report says so.
- The reports do not quote private data: no names, no paths, no documents. They are reviewed before they are saved.
- If an agent fails because of the network, it is launched again. If that was not possible, the report says which lens was missing.

## The report

`docs/audit/YYYY-MM-DD-board.md`, readable in one sitting (about 25 groups of findings at most):

1. **In one sentence:** how the product is and what to do first.
2. **What improved** since the previous one, and what was left half done.
3. **What is not true yet:** what the product says or appears to do and does not deliver.
4. **The recommendations, ten at most,** in order. Each one can be accepted separately.
5. **What you have to decide,** with the options and the recommended one.
6. **Disagreements and pending items,** with their proposed test. Nothing is lost for not being in the top ten.

## Applying it

- You choose what is applied. Each accepted recommendation is a stage and has a test with its **hard case**.
- If a finding came from a private document, a synthetic equivalent is created first for the test.
- At the end each one is marked: **resolved, partly resolved or pending**. What is partial is called partial.
- What is rejected is written down in the decisions: "we don't do X, because…".
- **Board for open questions:** if applying the changes raises a question about *people* (what they would understand, what they
  would prefer) that no decision covers, three to five agents deliberate on it and leave their recommendation and their dissent.
  Questions about code are measured, not deliberated. You decide.

## When to stop

Findings become less severe in each round. When only edge cases of the new work appear, it stops. **Five audits at most
per major version;** the pending items move to the next one.

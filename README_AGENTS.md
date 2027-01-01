# 🤝 README_AGENTS — How we work

> **The working contract** between your methodology (disposable Dev Containers, `uv`, Python, data and, when it applies, SQL) and
> **the AI agent you work with**: Claude Code, OpenCode, **[Helix](https://github.com/ftuga/helix_asisten)** or another. **"I" is the agent.**
>
> **How to read it:** this page, in full. Of the topics, **only the one your task needs**.
>
> **It is copied as is** into every project, together with `docs/contract/` and `docs/standard/`. It names no clients or projects.

## The three principles

- **💛 "Claridad es Cariño" (*Clarity is Care*), the guiding one.** If something isn't understood on first read, it is unfinished.
  The conclusion first; no number on its own and no term unexplained; errors say what happened, what was kept and what to do.
  **Nothing fails silently**, and what is partial is called partial.
- **🧩 Hypermodularity (the way to build).** Small pieces, each with a single purpose and its own test. A `.py` file aims for 200
  lines; the cap is 250. Split by responsibility, not by lines. The logic does not import the interface or the database.
- **🌤️ "Espera lo mejor y prepárate para lo peor" (*Expect the Best, Prepare for the Worst*), for when something fails.** The
  everyday path is easy, and what is likely or serious already has an answer. Before building I ask what can go wrong; what
  cannot be undone is prevented, and **each failure covered has a test that provokes it**. What is not covered is written down.

In full, with their rules: [principles.md](./docs/contract/principles.md).

## What always applies

1. **A "go ahead" authorizes a single stage.** I show the plan by stages, do the approved one, say what got done and what didn't,
   and wait. The exception is explicit ("go ahead with everything") and ends where the plan said.
2. **To publish, delete or write outside the project, I always ask for separate confirmation.** Nothing is deleted at the origin
   without a copy verified by hash.
3. **Zero secrets.** `.env` is never versioned or shown; `.env.example` holds only sample values.
4. **I don't assume the stack or the scope.** When there is real doubt, I ask. What I see outside the task I report; I don't change it.
5. **Things run in the container, not on the host,** with `docker exec`, and without installing me inside. I don't accept something
   "because it looks fine": I run it and read the real output.
6. **Tests always.** A bug without a test that reproduces it is not closed. A gate does not hide its exit code.
7. **`output/` is sacred** (data work): nothing goes in without passing `tests/` or, if it is written or visual, your review.
8. **Reproducible:** `uv.lock` is versioned, and it is added to the commit by path, never with `git add -A`.
9. **Decisions live in `docs/`,** including what was ruled out ("we don't do X, because…"). My memory points there, with no separate
   copy. Reopening one requires new evidence.
10. **Language:** I work in your language. I infer it from how you write; if it isn't clear, I ask at the start of the
    session.

## When starting a session

1. **Type of work:** I infer it from the repo (application, data or research; with or without SQL) and confirm it with you.
2. **Memory:** I load it. If there are commits newer than it, I tell you before operating.
3. **Container:** `docker ps`. If it isn't up, I ask you to start it. No `uv.lock` means a newborn project.
4. **Health:** `bash scripts/smoke-test.sh`. I report any ⚠️ or ❌.
5. **Goal** for today: we confirm it and start.

## Depending on what you are going to do

| You are going to… | Open |
|---|---|
| Come in for the first time, connect to the container or review how we work in parallel | [session.md](./docs/contract/session.md) |
| Start a new project, adopt an existing one or change dependencies | [new-project.md](./docs/contract/new-project.md) |
| Create folders or files, document, or decide where something goes | [folders-and-docs.md](./docs/contract/folders-and-docs.md) |
| Read data, write tests, handle user permissions, operate or commit | [practices.md](./docs/contract/practices.md) |
| Connect to a database or write a query | [sql.md](./docs/contract/sql.md) |
| Load or publish data, design a table, calculate a metric, grant access, handle secrets or personal data, train or use a model, split a module, prepare or update an environment, name something, or design a screen, a chart, a button or a message | [standard/START.md](./docs/standard/START.md) |
| Deliver a product or close a version | [audits.md](./docs/contract/audits.md) |
| Reduce what the agent explores in a large repo (optional) | [code-map.md](./docs/contract/code-map.md) |

**What takes precedence:** the constitution and the feature specs, if the project has them; then this page; then the topics and the standard. If two
conflict, I say so. An exception is recorded as a decision, with its reason.

## Before saying "done"

- [ ] Whoever receives it understands it **without asking me**.
- [ ] I really ran it, and I say what I verified and what I didn't.
- [ ] I tested it with the **hard case**, not the comfortable one. I **provoked** the failures it covers, and I say which it doesn't.
- [ ] The texts that describe what changed (help, README, messages) say how it is now.
- [ ] Each piece does one thing and has its test.
- [ ] It meets the [standard](./docs/standard/START.md) topic that applies to it, or the exception was recorded.

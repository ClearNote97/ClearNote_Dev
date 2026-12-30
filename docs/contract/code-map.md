# Optional accelerator: a code map for agents (`graft`)

> _**OPTIONAL** — a recommendation to optimize work with AI agents. It is **NOT** part of the template:
> it is not preinstalled, it is not a project dependency, and each person decides whether to use it. It is a **developer's** tool._

**The problem:** in every session, the agent starts blind and **re-explores** the repo before touching anything — exploratory reads that cost time and tokens (exactly what the *brief before spawn* doctrine tries to avoid).

**What [`graft`](https://github.com/trailhq/graft) does:** it builds a graph of the code **once** and writes it as **linked markdown** (one node per system/API/concept). The agent **reads that map** instead of rediscovering. It is **descriptive, auto-generated, always fresh** documentation → it complements your `docs/` ([documentation](./folders-and-docs.md)); it does **not** replace your prescriptive specifications or this contract.

## Where it runs — on the HOST, not in the container
`graft` is a **file** tool (it parses with tree-sitter), not a runtime tool: it does not need Python, the DB or the container. Since the workspace is **bind-mounted** in the container (the files are the same bytes on host and container), the `graft/` it generates is visible **from both sides at once**. Run it in **WSL, against the repo root** — no `docker exec`.

## Installation — choose one (the dev decides)
```bash
# A) Temporary, no global installation (respects the npm doctrine: nothing global that persists):
DO_NOT_TRACK=1 npx @nanonets/graft@<pinned-version> init

# B) Global, if you use it daily:
npm install -g @nanonets/graft@<pinned-version>
DO_NOT_TRACK=1 graft init
```
> Pin the version (`@x.y.z`), check its *release age* and verify the publisher (`@nanonets`) before installing.
> Install it **outside** the project's manifest (it is dev tooling, not an app dependency).

## Hardening (security)
- **Safe default = Pass 1** (structural, tree-sitter): **no LLM, no API key, no code egress.** It covers most of the value.
- **Pass 2** (conceptual summaries) **sends code to an LLM** → use it **only by explicit decision**: a **local** model preferred; with a cloud provider, **only with the client's consent** (in projects with confidentiality, the code leaves the environment).
- **Telemetry off:** `DO_NOT_TRACK=1` or `graft telemetry disable`.

## Versioning the graph
By default `graft` ignores `graft/`. I recommend the opposite for team knowledge: **version the nodes** `graft/*.md` (they travel in the clone → the agent reads them instantly) and leave **only the cache** `graft/.graph/` in `.gitignore`.

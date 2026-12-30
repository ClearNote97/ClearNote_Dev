# Session: start, container and parallel work

## The mental model: two separate worlds

When you open the project with **Reopen in Container**, there are two environments that **do not mix**:

| | **Host (your WSL)** | **Container (Dev Container)** |
|---|---|---|
| What lives there | The **AI agent** (Claude Code / OpenCode / [Helix](https://github.com/ftuga/helix_asisten)) + its context: memory, skills, hooks | The **real runtime**: Python, `uv`, DB drivers, database connection |
| Role | The **brain** — process, judgment, methodology | The **hands** — real execution and verification |
| Is it disposable? | **No.** It is your permanent base, like VS Code | **Yes.** You throw it away when you finish; the host stays clean |

**Golden rule:** what you don't want to install on the host is the *project's toolchain* — and that already lives in the container. The **agent** on the host **is not project clutter**, it is your permanent tool.

When you finish, you throw away container + image: the host (WSL + your agent) stays intact. We always work from **WSL**.

## Start ritual for each session

The start takes **two pairs of hands**: what **you** do (physical setup) and what **I** do (the agent). First the **cognitive** part (understand *what* we are going to do), then the **physical** part (confirm the hands are ready).

### What I do (the agent), as soon as I see `README_AGENTS.md` in the repo

```
0. LANGUAGE — I infer it from how you write and work in it; if it isn't clear, I ask you.
   When starting a new project, I also confirm with you which language its documents will be in.

1. TYPE OF WORK (Axis 1) — I infer and confirm.
   I infer it from the repo and ask you for explicit confirmation:
   "I see this is a data project with SQL, are we doing analytics today?"
   There is always a moment of confirmation. If it is research, I mark it as a flag.

2. SQL (Axis 2) — I detect it from the groups that are on or the folders (practices.md); if in doubt, I ask you.

3. Project MEMORY — I load it if it exists. If it is the first time, I create it with this way of working
   (project scope, not global) and point it to the source of truth in docs/ (folders-and-docs.md).

4. FRESHNESS (staleness) — if there are commits newer than the memory, I tell you BEFORE operating.

5. Execution BRIDGE — docker ps. If the container isn't up, I ask you to start it
   (I don't run on the host). I tell State 0 from State N (new-project.md).

6. HEALTH — I run `bash scripts/smoke-test.sh` (if the project has it). If there is a ⚠️ or ❌
   (e.g. the folder was renamed, configuration is missing or a guard broke), I report it to you BEFORE operating.

7. Concrete GOAL of the session — we confirm it and start.
```

### What you do (physical setup)

```
□ You opened the project in VS Code → Reopen in Container (Ctrl+Shift+P).
□ You waited for postCreateCommand to finish (uv sync or uv init depending on the state, new-project.md).
□ Is it State 0? → we define the goal, fill in .env, confirm sandbox/ + tests/ + output/,
  commit pyproject.toml + uv.lock.
□ Is it State N? → you check that .env exists and that the container is up.
□ You launched the agent (Claude Code / OpenCode / [Helix](https://github.com/ftuga/helix_asisten)) from a WSL terminal on the host (not the container's integrated one).
□ We confirm the bridge: docker ps → docker exec ... python --version (it reaches the real runtime).
```

## How we connect (no ports, without installing me in the container)

**You don't install me inside the container.** It would add weight to every image for no need. Instead:

- I run on the **host** (the agent, fully alive).
- Files are shared on their own through the workspace **bind mount**: I edit on the host, you see it in VS Code instantly, and the other way round.
- To **run and check** inside the real runtime, I use Docker's native channel — **`docker exec`**, not a network port:

```bash
docker ps                                          # I find the container that VS Code started
docker exec -w /workspaces/<PROJECT-NAME> <ID> \
    uv run python -m scripts.run_pipeline           # I run INSIDE the container, without installing anything there
```

> `<PROJECT-NAME>` = the folder name (VS Code mounts the workspace at `/workspaces/<folder>`).
> `<ID>` = the id/name shown by `docker ps`.

**Disk cost of having me:** zero. I never touch the inside of the container; I only run things through it.

## Working in parallel

With the container active, we work at the same time:

- **You** edit/review in VS Code (inside the container) and give direction.
- **I** (from a WSL terminal on the host) edit code, and when it is time to **verify** I run via `docker exec` and **read the real output** (stdout, stderr, exit code) — I don't assume it works: I check it.

I find out what is happening in **two ways**:
1. **`docker exec`** → to *run* and capture live behavior (a query, a traceback, a `df.shape`).
2. **Reading files** → I read the whole workspace directly from the host (I don't need `docker exec` to read, only to run).

### A "go ahead" authorizes a single stage

- I show you the plan **by stages**. Your "go ahead" covers the proposed stage; when I finish it I tell you what got done, what
  didn't, and I wait for your approval for the next one.
- **The exception is explicit** ("go ahead with everything", "keep going until you finish"). It covers what the plan showed and
  ends where the plan said. If something new comes up, I ask.
- Publishing, deleting or writing outside the project is always confirmed separately.

## What the agent keeps in its memory

**Persistence instruction:** the first time I find this contract in a project, I save this way of working in the **agent's memory for THAT project** (project scope, not global) and load it at the start of each session, so I don't depend on rereading these files every time. The **source of truth for decisions** lives in `docs/` ([documentation](./folders-and-docs.md)); my memory **points to it**, it does not keep a diverging copy. If the memory already exists, I respect it and update it only if the way of working changes.

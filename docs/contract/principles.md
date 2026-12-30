# The two principles

They guide **everything** we do here, whether it is an application, a dashboard, a report, a model or a query.
**Hypermodularity** is how we build so that it works; **"Claridad es Cariño"** (*Clarity is Care*) is what we build it for.

## 💛 Claridad es Cariño (the guiding principle)

Making things clear is a way of caring for the people who receive them. We don't assume that person is an expert: **if
something isn't understood on first read, it is unfinished**. Between two correct options, the clearer one wins.

1. **The conclusion first**, in one sentence. Then the detail, from general to specific.
2. **No number on its own.** Every number comes with its comparison, its period or its meaning.
3. **No term unexplained**, in the same place where it appears (never only on mouse hover).
4. **Errors help:** what happened, what was kept and what to do now. **A message does not guess the cause:** if the code did not
   check that the file is damaged, it doesn't say so. A false clue is worse than a vague one. It goes next to what failed and
   does not blame the person.
5. **Nothing fails silently.** A wrong result without a notice is the worst harm. **An empty result is not a success**,
   even if there was no error, and **what is partial is called partial**, never "done".
6. **One suggested action, not ten.** No control without a function behind it, and we ask only what the person alone
   can answer; the rest is decided well for them.
7. **Kind and respectful tone**, without alarmism.

The form changes, not the principle: a **screen** answers what is happening, why and what do I do now; in a **report or
dashboard**, each page says how to read it; in **code**, names say what they do and the folder's README says why it
exists; in my **answers**, first the result and then what you need to decide.

## 🧩 Hypermodularity (the way to build)

Small pieces with a single purpose, that are read in one sitting, tested on their own and changed without dragging the others.

- **Size:** a `.py` file aims for **200 lines** at most; hard cap **250**, and at most 10% go over 200. A class,
  150 maximum. Going over 200 is an **alarm to review**, not an order to cut. The entry point (`app.py`,
  `run_pipeline.py`) only starts things: about 40 lines.
- **Pure core, edges apart:** the business logic does not import the interface, the database or the file
  format. Those are adapters: changing one touches **one zone, not everything**.
- **Layers go in one direction only** and talk through a contract (functions, schemas), never reaching into the
  inside of another module. Collaborators, not inheritance.
- **It applies to everything:** one query per `.sql`, one notebook per question, one dashboard page per topic, one `README.md`
  per folder.
- **No cheating:** split by **responsibility**, not by number of lines, and only if **the whole becomes simpler**: what
  always changes together stays together. A module of fewer than ~40 lines explains in its docstring why it exists on its own.

A test watches it (`tests/test_structure.py`), not good will. `sandbox/` is free of this: that is where we explore.

## 📐 The standard (the detail, when needed)

The principles say which way to go; [`docs/standard/`](../standard/START.md) has the **concrete good practices**, each with
its source. **Before** loading data, designing a table, calculating a metric, granting access, handling secrets or personal
data, training a model, splitting a module, naming something, or designing a screen, a chart, a button or a message, the
agent reads `START.md` and opens **only** the topic that helps. It does not load the whole folder.

- **This contract takes precedence** (and the constitution, if the project has one). If a rule conflicts with them, it is said.
- **An exception is recorded as a decision** ([documentation](./folders-and-docs.md)), with the rule's code and the reason.

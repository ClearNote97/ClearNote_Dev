# `standard/` — Good practices, close at hand

Concrete rules taken from technical books, each with its source and page. The principles say where to go; this says how.

**How to use it:** enter through [`START.md`](./START.md), which leads to the topic, and the topic to each rule. Open only
what you need: that way the agent does not spend tokens on what it will not use.

- **What takes precedence:** the contract (`README_AGENTS.md`) and, if the project has one, the constitution. The standard
  adds the detail.
- **An exception?** Record it as a decision in `docs/`, with the rule code (`CB-009`) and the reason.
- **Do not edit it here:** it is an identical copy in every ClearNote template. A new rule is proposed and approved
  separately, and reaches all of them alike.

`tests/test_standard.py` checks that there are no broken links, orphan rules or files that are too long.

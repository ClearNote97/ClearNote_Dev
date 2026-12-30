# `docs/contract/` — How we work, by topic

The detail of [`README_AGENTS.md`](../../README_AGENTS.md). That page has what always applies and the table that says which topic
to open; here, each topic is separate, so the agent reads only the one its task needs.

- **It is an identical copy** in all ClearNote templates. What is specific to a project goes in `AGENTS.md`, not here.
- **If something conflicts,** `README_AGENTS.md` takes precedence.
- **A new topic?** One file, one purpose, and its row in the start page table.

`tests/test_contract.py` checks that there are no broken links, orphan topics or pages that are too long.

# tests/ — Verification (the gate)

Nothing is accepted without passing through here. Every fixed bug first gets a test that reproduces it.
Always cover: **happy path + edge cases + empty state**.

| Folder or file | Role |
|---|---|
| `test_structure.py` | Hypermodularity: size of files and classes. `LEGACY` is the list of what may only shrink. |
| `test_contract.py` | `README_AGENTS.md` and `docs/contract/`: links, size, and the rules that always apply in plain view. |
| `test_standard.py` | `docs/standard/`: no broken links, orphan rules or long files. |
| `test_layers.py` | The layers of `src/` go in one direction only, and one module uses from another only what it publishes. |
| `test_modules.py` | The shape of `src/modules/` (optional): names, no empty folders, a single database. |
| `backend/` | Tests for the API, services and use cases. |
| `frontend/` | Tests for the interface. |
| `database/` | Tests for models, repositories, migrations and governance. |
| `analytics/` | Tests for the analytical logic. |
| `acceptance/` | Acceptance tests **per feature**, against the matching `spec.md`. |
| `modules/<module>/` | Tests for each business module, if the project has them. Created with the first one. |
| `utils/` | Tests for the utilities in `src/utils` (Polars). |

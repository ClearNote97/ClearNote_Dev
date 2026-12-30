# data/ — Project data (outside the code)

Data that the project consumes or produces. **Heavy content is not versioned** (see `.gitignore`);
the folders and their READMEs are.

| Folder | Role |
|---|---|
| `seeds/` | Seed data to initialize/populate the DB (small, versionable). |
| `storage/` | Working storage: raw, processed, models, exports. |
| `tests/` | Small, fixed datasets used by the tests (data fixtures). |

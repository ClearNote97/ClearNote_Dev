# medallion/silver — Cleaning and standardization

Bronze normalized into **canonical concepts**: types, keys, deduplication, mappings.

- **`procedures/`** — inter-layer SPs (bronze→silver). *(Create it when you need it.)*

If a validation fails, the load stops. Setting rows aside and continuing is a written decision, with its reason and its count
([CB-015](../../../../docs/standard/rules/CB-015.md)).

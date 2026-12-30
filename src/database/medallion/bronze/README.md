# medallion/bronze — Raw landing

Data as it arrives from the source, not transformed (fidelity > convenience).

- **`ingest/`** — loaders (file→bronze), "stage 0 SPs" in Python. *(Create it when you ingest.)*
- Source with a **stable schema** → table with typed columns.
- Source whose **schema drifts** → a single `row_data jsonb` column with the full raw row
  (zero loss, safe against new columns). Standardization happens in `silver/`.

> **Before you call a source "ready", run a pilot with a REAL file** (not only mocks):
> it uncovers manifest files, wrongly autodetected sheets and "successful" loads with 0 mapped columns
> (red flag: a green `try/catch` is not enough — look at the coverage).

**Each row keeps when it arrived and where it came from.** Repeating a load does not duplicate, and late data lands on the date it happened:
[data flows](../../../../docs/standard/topics/data-flows.md).

# SQL: writing and running queries

## Two ways to call the `.sql`

**Mode A — raw SQL (untouched):** I read the file (path from the project root) and run it as is, without modifying anything.
```python
query = open("data/sql/my_query.sql", encoding="utf-8").read()
df = pd.read_sql(query, engine)
```

**Mode B — parameterized SQL:** the `.sql` has `:name` markers and the values travel **separately** from the text (bound parameters). Never `.format()`, `.replace()` or f-strings to insert a value: an apostrophe (`O'Higgins`) breaks the query and a malicious text rewrites it.
```python
from sqlalchemy import bindparam, text

# data/sql/sales.sql:  SELECT ... WHERE sale_year = :year AND site_id IN :site_ids
query = text(open("data/sql/sales.sql", encoding="utf-8").read())
query = query.bindparams(bindparam("site_ids", expanding=True))   # only for lists

df = pd.read_sql(query, engine, params={"year": 2026, "site_ids": [101, 102, 103]})
```
The analytics template already has it done: `run_query("sales.sql", engine, year=2026, site_ids=[101, 102, 103])` (`src/db/queries.py`).

> **What cannot be bound** is table or column names. If one must vary, it is chosen from a closed list written in the code; it never comes from outside.

## Query catalog: one `.sql` per purpose

Every query lives in `data/sql/` as an independent `.sql` file, **never embedded in Python** (no f-strings, no triple-quoted strings). SQL is *data*, not embedded code: Python only reads it, runs it with `pd.read_sql` and moves the result.

1. **Single source.** Every query in `data/sql/*.sql`. Zero SQL embedded in `.py`.
2. **One file, one purpose.** Each `.sql` solves **one** complete intent. Two intents → two files; no mega-`.sql` with everything.
3. **Self-describing name.** The name says **what it does** (action + object), not a table name or an opaque sequence number. `snake_case`, lowercase, `.sql` (e.g. `list_views_and_schemas.sql`). Listing `data/sql/` reveals the full repertoire **without opening a single file**.
4. **Bound parameters.** If the query varies, a `:name` marker and the value in `params` (Mode B); it is never pasted into the text.
5. **Identifiers come out as text** (`CAST(id AS VARCHAR(30))`): a long number loses digits when pandas reads it as a decimal.
6. **UTF-8 and one statement per file** (unless the purpose itself is a batch).
7. **(Optional, as it grows)** group by phase in subfolders: `data/sql/discovery/`, `data/sql/extraction/`.
8. **Consistent language in names:** choose one language for the catalog and keep to it (don't mix `listar_vistas` with `extract_views`).

**Why:** traceability and review by *diff*, reuse, a clean separation of judgment↔execution, and —key in migrations— **the `.sql` IS the repointable deliverable**: the source is changed inside the file without touching Python.

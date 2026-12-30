# src/utils — Cross-cutting utilities (Polars-first)

Pure, reusable functions on **Polars** DataFrames:

- `clean_whitespace.py` — normalizes spaces, turns empty strings into null, drops null rows.
- `format_variables.py` — dates, integers and decimals. It asks for the format (`date_format`, `timestamp_unit`, `decimal`) and
  **fails if something cannot be converted**; with `errors="null"` it leaves the value as null and warns how many there were.
- `index_management.py` — consolidates unique IDs across several DataFrames.

> Polars is immutable and has no index: each function returns a new DataFrame.

# src/utils — Utilidades transversales (Polars-first)

Funciones puras y reutilizables sobre DataFrames de **Polars**:

- `clean_whitespace.py` — normaliza espacios, vacíos → null, descarta filas nulas.
- `format_variables.py` — fechas, enteros y decimales. Pide el formato (`date_format`, `timestamp_unit`, `decimal`) y
  **falla si algo no convierte**; con `errores="nulo"` lo deja en null y avisa cuántos fueron.
- `index_management.py` — consolida IDs únicos entre varios DataFrames.

> Polars es inmutable y sin índice: cada función devuelve un DataFrame nuevo.

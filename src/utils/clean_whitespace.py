"""Whitespace cleaning in Polars DataFrames.

First step of the flow: normalizes column names and text cells, turns empty strings into
null and removes completely empty rows. It does not modify the original DataFrame (Polars
is immutable: each operation returns a new one).
"""

import polars as pl


def strip_whitespace(df: pl.DataFrame) -> pl.DataFrame:
    """Normalize spaces in column names and in text cells.

    - Trims the ends and collapses inner spaces in column names.
    - Does the same in text cells (String columns, and categories, which come out as text).
    - Turns empty strings into null and drops rows that are completely null.
    """
    # Column names: collapse inner spaces + trim the ends
    df = df.rename({c: " ".join(c.split()) for c in df.columns})

    # Categories (parquet) are cleaned as text
    df = df.with_columns(
        pl.col(c).cast(pl.String)
        for c, t in df.schema.items()
        if isinstance(t, pl.Categorical | pl.Enum)
    )

    # Text cells: collapse spaces, trim the ends and empty string -> null
    df = df.with_columns(
        pl.col(pl.String).str.replace_all(r"\s+", " ").str.strip_chars().replace("", None)
    )

    # Drop rows that are completely null
    df = df.filter(~pl.all_horizontal(pl.all().is_null()))

    return df

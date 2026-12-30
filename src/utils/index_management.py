"""Consolidation of unique identifiers across several Polars DataFrames.

Note: rewritten in Polars (the template is Polars-first). Unlike pandas, Polars has
NO index, so the `set_index` parameter was removed.
"""

from typing import Literal

import polars as pl


def consolidate_unique_ids(
    dataframes: list[pl.DataFrame],
    col_id: str = "ID",
    return_as: Literal["dataframe", "list", "set"] = "dataframe",
) -> pl.DataFrame | list | set:
    """Consolidate the unique IDs found in several DataFrames.

    Parameters
    ----------
    dataframes : list of pl.DataFrame
        DataFrames to consolidate.
    col_id : str, default 'ID'
        Name of the column with the unique identifier.
    return_as : {'dataframe', 'list', 'set'}, default 'dataframe'
        - 'dataframe': one-column DataFrame (`col_id`).
        - 'list': sorted list of unique IDs.
        - 'set': set of unique IDs.

    Raises
    ------
    ValueError
        If `dataframes` is empty or `return_as` is not valid.
    KeyError
        If any DataFrame does not have the `col_id` column.
    """
    if not dataframes:
        raise ValueError("The list of DataFrames is empty")

    unique_ids: set = set()
    for df in dataframes:
        if col_id not in df.columns:
            raise KeyError(f"Column '{col_id}' does not exist in one of the DataFrames")
        unique_ids |= set(df.get_column(col_id).drop_nulls().unique().to_list())

    if return_as != "set" and len({isinstance(i, str) for i in unique_ids}) > 1:
        raise TypeError(f"'{col_id}' mixes text and numbers: read the identifiers as text")

    print(f"✅ Total unique IDs consolidated: {len(unique_ids)}")

    if return_as == "set":
        return unique_ids
    if return_as == "list":
        return sorted(unique_ids)
    if return_as == "dataframe":
        return pl.DataFrame({col_id: sorted(unique_ids)})

    raise ValueError("return_as must be 'dataframe', 'list' or 'set'")

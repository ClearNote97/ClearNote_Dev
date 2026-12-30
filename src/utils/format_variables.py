"""Conversion of variable formats (dates, integers, decimals) in Polars.

By default they **fail visibly**: if a value cannot be converted, `ValueError` is raised with
the column, how many values fail and some examples. To accept the loss on purpose,
`errors="null"` leaves those values as null and issues a warning with the count.

Each function returns a new DataFrame. A column that does not exist raises `KeyError`.
"""

import warnings
from collections.abc import Callable
from typing import Literal

import polars as pl

TimestampUnit = Literal["ms", "s", "excel"]
Errors = Literal["error", "null"]
Decimal = Literal[".", ","]

_ISO8601 = (
    "%Y-%m-%dT%H:%M:%S%.f",
    "%Y-%m-%d %H:%M:%S%.f",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M",
)


def _report(before: pl.Series, after: pl.Series, target: str, errors: Errors) -> pl.Series:
    """Raise (or warn, with `errors="null"`) if the conversion created new nulls."""
    if errors not in ("error", "null"):
        raise ValueError('errors must be "error" or "null"')
    bad = before.filter(before.is_not_null() & after.is_null())
    if bad.is_empty():
        return after
    examples = bad.unique(maintain_order=True).head(5).to_list()
    message = (
        f"Column '{before.name}': {len(bad)} of {len(before)} values "
        f"could not be converted to {target}. Examples: {examples}"
    )
    if errors == "error":
        raise ValueError(message)
    warnings.warn(f"{message} (left as null)", stacklevel=5)
    return after


def _convert(
    df: pl.DataFrame, columns: list[str], function: Callable[[pl.Series], pl.Series]
) -> pl.DataFrame:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise KeyError(f"Columns that do not exist: {missing}. Available: {df.columns}")
    return df.with_columns([function(df.get_column(c)).alias(c) for c in columns])


def _to_datetime(
    series: pl.Series,
    date_format: str | None,
    timestamp_unit: TimestampUnit | None,
    errors: Errors,
) -> pl.Series:
    if series.dtype == pl.Datetime:
        return series
    if series.dtype == pl.Date or series.null_count() == len(series):
        return series.cast(pl.Datetime("us"))

    if series.dtype.is_numeric():
        if timestamp_unit not in ("ms", "s", "excel"):
            raise ValueError(
                f"Column '{series.name}': it is numeric, specify timestamp_unit "
                '("excel" for Excel serial numbers, "s" or "ms" for epoch)'
            )
        # To milliseconds since 1970 (the Excel serial is decimal days since 1899-12-30)
        if timestamp_unit == "excel":
            seconds = ((series.cast(pl.Float64) - 25569) * 86400).round(0)
            millis = seconds * 1000
        else:
            millis = series * (1000 if timestamp_unit == "s" else 1)
        dates = millis.cast(pl.Int64, strict=False).cast(pl.Datetime("ms")).cast(pl.Datetime("us"))
    else:
        if not date_format:
            raise ValueError(
                f"Column '{series.name}': specify date_format. Without it, 03/04/2026 can be read "
                'as 3 April or as 4 March. Examples: "%d/%m/%Y", "%Y-%m-%d", "ISO8601"'
            )
        dates = _text_to_datetime(series, date_format)

    return _report(series, dates, "date", errors)


def _text_to_datetime(series: pl.Series, date_format: str) -> pl.Series:
    """With time if the format includes it; if not, at midnight. `ISO8601` accepts both."""
    with_time = _ISO8601 if date_format == "ISO8601" else (date_format,)
    date_only = "%Y-%m-%d" if date_format == "ISO8601" else date_format
    text = pl.col("x")
    attempts = [text.str.to_datetime(f, time_unit="us", strict=False) for f in with_time]
    if not any(mark in date_only for mark in ("%H", "%I", "%T", "%R", "%s")):
        attempts = [
            *(attempts if date_format == "ISO8601" else []),
            text.str.to_date(date_only, strict=False).cast(pl.Datetime("us")),
        ]
    date = pl.coalesce(attempts)
    # With %Y, "03/04/26" is read as year 26: it is a two-digit year, not a date
    return series.to_frame("x").select(pl.when(date.dt.year() >= 1000).then(date)).to_series()


def format_datetime(
    df: pl.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errors: Errors = "error",
) -> pl.DataFrame:
    """Convert columns to date and time, **keeping the time**.

    - `date_format`: required for text columns (`"%d/%m/%Y"`, `"ISO8601"`…).
    - `timestamp_unit`: required for numeric columns — `"ms"`, `"s"` or `"excel"`.
    - `errors`: `"error"` (default) raises; `"null"` leaves null and warns.
    """
    return _convert(df, columns, lambda s: _to_datetime(s, date_format, timestamp_unit, errors))


def format_dates(
    df: pl.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errors: Errors = "error",
) -> pl.DataFrame:
    """Same as `format_datetime`, but **dropping the time** (the result is `Date`)."""
    return _convert(
        df, columns, lambda s: _to_datetime(s, date_format, timestamp_unit, errors).dt.date()
    )


def _to_number(series: pl.Series, decimal: Decimal) -> pl.Series:
    """Text ready for `cast`: no spaces, with a decimal point (null if the format does not fit)."""
    if decimal not in (".", ","):
        raise ValueError('decimal must be "." or ","')
    if series.dtype != pl.String:
        return series
    text = series.str.strip_chars()
    if decimal == ",":
        # 1.234.567,89 → 1234567.89. The dot is removed only if it separates thousands:
        # "1.5" is not 15.
        valid = text.str.contains(r"^[+-]?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?$")
        clean = text.str.replace_all(".", "", literal=True).str.replace(",", ".", literal=True)
        text = clean.to_frame("x").select(pl.when(valid).then(pl.col("x"))).to_series()
    return text


def format_int(
    df: pl.DataFrame, columns: list[str], decimal: Decimal = ".", errors: Errors = "error"
) -> pl.DataFrame:
    """Convert columns to integer (`Int64`). A value with decimals cannot be converted.

    Identifiers (ID card numbers, codes) are text: do not pass them through here.
    """

    def convert(series: pl.Series) -> pl.Series:
        number = _to_number(series, decimal)
        if number.dtype == pl.String:
            number = number.str.replace(r"\.0*$", "")  # "2.0" is an integer; "1.5" is not
        elif number.dtype.is_float() or number.dtype.is_decimal():
            whole = (number.floor() == number).fill_null(False)
            if number.dtype.is_float():
                whole &= number.is_finite().fill_null(False)
            number = number.to_frame("x").select(pl.when(whole).then(pl.col("x"))).to_series()
        return _report(series, number.cast(pl.Int64, strict=False), "integer", errors)

    return _convert(df, columns, convert)


def format_flt(
    df: pl.DataFrame, columns: list[str], decimal: Decimal = ".", errors: Errors = "error"
) -> pl.DataFrame:
    """Convert columns to decimal (`Float64`).

    With `decimal=","` it reads the Colombian format: `1.234,56` → `1234.56`.
    """
    return _convert(
        df,
        columns,
        lambda s: _report(
            s, _to_number(s, decimal).cast(pl.Float64, strict=False), "decimal", errors
        ),
    )

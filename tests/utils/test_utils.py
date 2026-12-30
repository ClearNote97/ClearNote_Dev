"""Utilities in src/utils (Polars): normal case, edge cases and empty."""

from datetime import date, datetime
from decimal import Decimal

import polars as pl
import pytest

from src.utils.clean_whitespace import strip_whitespace
from src.utils.format_variables import format_dates, format_datetime, format_flt, format_int
from src.utils.index_management import consolidate_unique_ids


def col(values, dtype=None):
    return pl.DataFrame({"x": pl.Series(values, dtype=dtype)})


def x(df):
    return df["x"].to_list()


# --- Dates --------------------------------------------------------------------
def test_colombian_date_is_not_swapped():
    assert x(format_dates(col(["03/04/2026"]), ["x"], date_format="%d/%m/%Y")) == [date(2026, 4, 3)]


def test_text_without_format_is_rejected():
    with pytest.raises(ValueError, match="date_format"):
        format_dates(col(["03/04/2026"]), ["x"])


def test_number_without_unit_is_rejected():
    """Regression: an Excel serial without a unit ended up in 1970."""
    with pytest.raises(ValueError, match="timestamp_unit"):
        format_dates(col([46000]), ["x"])


@pytest.mark.parametrize(
    ("value", "unit"), [(46000.5, "excel"), (1765281600, "s"), (1765281600000, "ms")]
)
def test_numeric_values_with_unit(value, unit):
    df = col([value])
    assert x(format_datetime(df, ["x"], timestamp_unit=unit)) == [datetime(2025, 12, 9, 12)]
    assert x(format_dates(df, ["x"], timestamp_unit=unit)) == [date(2025, 12, 9)]


def test_iso_and_formats_with_time():
    df = col(["2026-01-05", "2026-01-05T08:30", "2026-01-05 08:30:15"])
    expected = [
        datetime(2026, 1, 5),
        datetime(2026, 1, 5, 8, 30),
        datetime(2026, 1, 5, 8, 30, 15),
    ]
    out = format_datetime(df, ["x"], date_format="ISO8601")
    assert x(out) == expected
    assert x(format_datetime(out, ["x"])) == expected  # already a date: no format needed
    out = format_datetime(col(["05/01/2026 14:05"]), ["x"], date_format="%d/%m/%Y %H:%M")
    assert x(out) == [datetime(2026, 1, 5, 14, 5)]


def test_invalid_date():
    """Regression: a bad date became null without a warning."""
    df = col(["01/02/2026", "31/02/2026", None])
    with pytest.raises(ValueError, match="1 of 3.*31/02/2026"):
        format_dates(df, ["x"], date_format="%d/%m/%Y")
    with pytest.warns(UserWarning, match="left as null"):
        out = format_dates(df, ["x"], date_format="%d/%m/%Y", errors="null")
    assert x(out) == [date(2026, 2, 1), None, None]


def test_a_two_digit_year_is_rejected():
    """Regression: 03/04/26 was read as year 26."""
    with pytest.raises(ValueError, match="1 of 1"):
        format_dates(col(["03/04/26"]), ["x"], date_format="%d/%m/%Y")


def test_cleans_categories():
    out = strip_whitespace(pl.DataFrame({"c": pl.Series([" a", "b "], dtype=pl.Categorical)}))
    assert out["c"].to_list() == ["a", "b"]


# --- Numbers --------------------------------------------------------------------
def test_integers():
    out = format_int(col(["1", " 2 ", "3.0", None, str(2**60 + 1)]), ["x"])
    assert out["x"].dtype == pl.Int64
    assert x(out) == [1, 2, 3, None, 2**60 + 1]
    assert x(format_int(col([1.0, None]), ["x"])) == [1, None]
    assert x(format_int(col([Decimal("2.00"), None]), ["x"])) == [2, None]


@pytest.mark.parametrize(
    "values", [["1", "x"], ["1", "1.5"], ["1", ""], [1.0, 1.5], [Decimal("1.0"), Decimal("1.5")]]
)
def test_a_bad_integer_does_not_pass_silently(values):
    with pytest.raises(ValueError, match="1 of 2"):
        format_int(col(values), ["x"])
    with pytest.warns(UserWarning):
        assert x(format_int(col(values), ["x"], errors="null")) == [1, None]


def test_decimal_with_comma():
    out = format_flt(col(["1.234,56", "0,5", "-10", None]), ["x"], decimal=",")
    assert x(out) == [1234.56, 0.5, -10.0, None]


@pytest.mark.parametrize(("value", "decimal"), [("1,5", "."), ("1.5", ","), ("1.23,4", ",")])
def test_ambiguous_decimal_is_rejected(value, decimal):
    with pytest.raises(ValueError, match="could not be converted to decimal"):
        format_flt(col([value]), ["x"], decimal=decimal)


# --- Common -----------------------------------------------------------------------
CASES = [
    (format_dates, {"date_format": "%d/%m/%Y"}),
    (format_datetime, {"date_format": "%d/%m/%Y"}),
    (format_int, {}),
    (format_flt, {}),
]


@pytest.mark.parametrize(("function", "kw"), CASES)
def test_missing_column(function, kw):
    with pytest.raises(KeyError, match="does_not_exist"):
        function(col(["1"]), ["does_not_exist"], **kw)


@pytest.mark.parametrize(("function", "kw"), CASES)
@pytest.mark.parametrize("values", [[], [None, None]])
def test_empty(function, kw, values):
    assert x(function(col(values, pl.String), ["x"], **kw)) == values


# --- Cleaning and identifiers -----------------------------------------------------
def test_cleaning():
    df = pl.DataFrame({" Col   A ": ["  x   y ", "", " "], "n": [1, 2, None]})
    out = strip_whitespace(df)
    assert out.to_dict(as_series=False) == {"Col A": ["x y", None], "n": [1, 2]}
    assert strip_whitespace(pl.DataFrame({"a": []}, schema={"a": pl.String})).is_empty()


def test_names_that_collide_after_cleaning():
    with pytest.raises(pl.exceptions.DuplicateError):
        strip_whitespace(pl.DataFrame({"a ": [1], "a": [2]}))


def test_ids():
    dfs = [pl.DataFrame({"ID": ["03", "01"]}), pl.DataFrame({"ID": ["01", "02", None]})]
    assert consolidate_unique_ids(dfs, return_as="list") == ["01", "02", "03"]
    with pytest.raises(ValueError, match="is empty"):
        consolidate_unique_ids([])
    with pytest.raises(KeyError):
        consolidate_unique_ids([pl.DataFrame({"other": [1]})])
    with pytest.raises(TypeError, match="mixes text and numbers"):
        consolidate_unique_ids([pl.DataFrame({"ID": [1]}), pl.DataFrame({"ID": ["1"]})])

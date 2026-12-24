"""Utilidades de src/utils (Polars): caso normal, casos borde y vacío."""

from datetime import date, datetime

import polars as pl
import pytest

from src.utils.clean_whitespace import limpiar_espacios_en_blanco
from src.utils.format_variables import format_dates, format_datetime, format_flt, format_int
from src.utils.index_management import consolidar_ids_unicos


def col(valores, dtype=None):
    return pl.DataFrame({"x": pl.Series(valores, dtype=dtype)})


def x(df):
    return df["x"].to_list()


# --- Fechas -------------------------------------------------------------------
def test_fecha_colombiana_no_se_invierte():
    assert x(format_dates(col(["03/04/2026"]), ["x"], date_format="%d/%m/%Y")) == [date(2026, 4, 3)]


def test_texto_sin_formato_se_rechaza():
    with pytest.raises(ValueError, match="date_format"):
        format_dates(col(["03/04/2026"]), ["x"])


def test_numero_sin_unidad_se_rechaza():
    """Regresión: un serial de Excel sin unidad quedaba en 1970."""
    with pytest.raises(ValueError, match="timestamp_unit"):
        format_dates(col([46000]), ["x"])


@pytest.mark.parametrize(
    ("valor", "unidad"), [(46000.5, "excel"), (1765281600, "s"), (1765281600000, "ms")]
)
def test_numericos_con_unidad(valor, unidad):
    df = col([valor])
    assert x(format_datetime(df, ["x"], timestamp_unit=unidad)) == [datetime(2025, 12, 9, 12)]
    assert x(format_dates(df, ["x"], timestamp_unit=unidad)) == [date(2025, 12, 9)]


def test_iso_y_formatos_con_hora():
    df = col(["2026-01-05", "2026-01-05T08:30", "2026-01-05 08:30:15"])
    esperado = [
        datetime(2026, 1, 5),
        datetime(2026, 1, 5, 8, 30),
        datetime(2026, 1, 5, 8, 30, 15),
    ]
    out = format_datetime(df, ["x"], date_format="ISO8601")
    assert x(out) == esperado
    assert x(format_datetime(out, ["x"])) == esperado  # ya es fecha: no pide formato
    out = format_datetime(col(["05/01/2026 14:05"]), ["x"], date_format="%d/%m/%Y %H:%M")
    assert x(out) == [datetime(2026, 1, 5, 14, 5)]


def test_fecha_invalida():
    """Regresión: una fecha mala quedaba en null sin aviso."""
    df = col(["01/02/2026", "31/02/2026", None])
    with pytest.raises(ValueError, match="1 de 3.*31/02/2026"):
        format_dates(df, ["x"], date_format="%d/%m/%Y")
    with pytest.warns(UserWarning, match="quedan en null"):
        out = format_dates(df, ["x"], date_format="%d/%m/%Y", errores="nulo")
    assert x(out) == [date(2026, 2, 1), None, None]


# --- Números --------------------------------------------------------------------
def test_enteros():
    out = format_int(col(["1", " 2 ", "3.0", None, str(2**60 + 1)]), ["x"])
    assert out["x"].dtype == pl.Int64
    assert x(out) == [1, 2, 3, None, 2**60 + 1]
    assert x(format_int(col([1.0, None]), ["x"])) == [1, None]


@pytest.mark.parametrize("valores", [["1", "x"], ["1", "1.5"], ["1", ""], [1.0, 1.5]])
def test_un_entero_malo_no_pasa_en_silencio(valores):
    with pytest.raises(ValueError, match="1 de 2"):
        format_int(col(valores), ["x"])
    with pytest.warns(UserWarning):
        assert x(format_int(col(valores), ["x"], errores="nulo")) == [1, None]


def test_decimal_con_coma():
    out = format_flt(col(["1.234,56", "0,5", "-10", None]), ["x"], decimal=",")
    assert x(out) == [1234.56, 0.5, -10.0, None]


@pytest.mark.parametrize(("valor", "decimal"), [("1,5", "."), ("1.5", ","), ("1.23,4", ",")])
def test_decimal_ambiguo_se_rechaza(valor, decimal):
    with pytest.raises(ValueError, match="no convierten a decimal"):
        format_flt(col([valor]), ["x"], decimal=decimal)


# --- Común ------------------------------------------------------------------------
CASOS = [
    (format_dates, {"date_format": "%d/%m/%Y"}),
    (format_datetime, {"date_format": "%d/%m/%Y"}),
    (format_int, {}),
    (format_flt, {}),
]


@pytest.mark.parametrize(("funcion", "kw"), CASOS)
def test_columna_inexistente(funcion, kw):
    with pytest.raises(KeyError, match="no_existe"):
        funcion(col(["1"]), ["no_existe"], **kw)


@pytest.mark.parametrize(("funcion", "kw"), CASOS)
@pytest.mark.parametrize("valores", [[], [None, None]])
def test_vacio(funcion, kw, valores):
    assert x(funcion(col(valores, pl.String), ["x"], **kw)) == valores


# --- Limpieza e identificadores ---------------------------------------------------
def test_limpieza():
    df = pl.DataFrame({" Col   A ": ["  x   y ", "", " "], "n": [1, 2, None]})
    out = limpiar_espacios_en_blanco(df)
    assert out.to_dict(as_series=False) == {"Col A": ["x y", None], "n": [1, 2]}
    assert limpiar_espacios_en_blanco(pl.DataFrame({"a": []}, schema={"a": pl.String})).is_empty()


def test_nombres_que_chocan_al_limpiar():
    with pytest.raises(pl.exceptions.DuplicateError):
        limpiar_espacios_en_blanco(pl.DataFrame({"a ": [1], "a": [2]}))


def test_ids():
    dfs = [pl.DataFrame({"ID": ["03", "01"]}), pl.DataFrame({"ID": ["01", "02", None]})]
    assert consolidar_ids_unicos(dfs, return_as="list") == ["01", "02", "03"]
    with pytest.raises(ValueError, match="vacía"):
        consolidar_ids_unicos([])
    with pytest.raises(KeyError):
        consolidar_ids_unicos([pl.DataFrame({"otra": [1]})])
    with pytest.raises(TypeError, match="mezcla texto y números"):
        consolidar_ids_unicos([pl.DataFrame({"ID": [1]}), pl.DataFrame({"ID": ["1"]})])

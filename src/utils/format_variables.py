"""Conversión de formatos de variables (fechas, enteros, decimales) en Polars.

Por defecto **fallan de forma visible**: si un valor no convierte, se lanza `ValueError` con
la columna, cuántos valores fallan y algunos ejemplos. Para aceptar la pérdida a propósito,
`errores="nulo"` deja esos valores en null y emite un aviso con el conteo.

Cada función devuelve un DataFrame nuevo. Una columna que no existe lanza `KeyError`.
"""

import warnings
from collections.abc import Callable
from typing import Literal

import polars as pl

TimestampUnit = Literal["ms", "s", "excel"]
Errores = Literal["error", "nulo"]
Decimal = Literal[".", ","]

_ISO8601 = (
    "%Y-%m-%dT%H:%M:%S%.f",
    "%Y-%m-%d %H:%M:%S%.f",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M",
)


def _reportar(antes: pl.Series, despues: pl.Series, destino: str, errores: Errores) -> pl.Series:
    """Lanza (o avisa, con `errores="nulo"`) si la conversión creó nulos nuevos."""
    if errores not in ("error", "nulo"):
        raise ValueError('errores debe ser "error" o "nulo"')
    malos = antes.filter(antes.is_not_null() & despues.is_null())
    if malos.is_empty():
        return despues
    ejemplos = malos.unique(maintain_order=True).head(5).to_list()
    mensaje = (
        f"Columna '{antes.name}': {len(malos)} de {len(antes)} valores "
        f"no convierten a {destino}. Ejemplos: {ejemplos}"
    )
    if errores == "error":
        raise ValueError(mensaje)
    warnings.warn(f"{mensaje} (quedan en null)", stacklevel=5)
    return despues


def _convertir(
    df: pl.DataFrame, columns: list[str], funcion: Callable[[pl.Series], pl.Series]
) -> pl.DataFrame:
    faltantes = [c for c in columns if c not in df.columns]
    if faltantes:
        raise KeyError(f"Columnas que no existen: {faltantes}. Disponibles: {df.columns}")
    return df.with_columns([funcion(df.get_column(c)).alias(c) for c in columns])


def _a_datetime(
    serie: pl.Series,
    date_format: str | None,
    timestamp_unit: TimestampUnit | None,
    errores: Errores,
) -> pl.Series:
    if serie.dtype == pl.Datetime:
        return serie
    if serie.dtype == pl.Date or serie.null_count() == len(serie):
        return serie.cast(pl.Datetime("us"))

    if serie.dtype.is_numeric():
        if timestamp_unit not in ("ms", "s", "excel"):
            raise ValueError(
                f"Columna '{serie.name}': es numérica, indica timestamp_unit "
                '("excel" para seriales de Excel, "s" o "ms" para epoch)'
            )
        # A milisegundos desde 1970 (el serial de Excel son días decimales desde 1899-12-30)
        if timestamp_unit == "excel":
            segundos = ((serie.cast(pl.Float64) - 25569) * 86400).round(0)
            milis = segundos * 1000
        else:
            milis = serie * (1000 if timestamp_unit == "s" else 1)
        fechas = milis.cast(pl.Int64, strict=False).cast(pl.Datetime("ms")).cast(pl.Datetime("us"))
    else:
        if not date_format:
            raise ValueError(
                f"Columna '{serie.name}': indica date_format. Sin él, 03/04/2026 puede leerse "
                'como 3 de abril o como 4 de marzo. Ejemplos: "%d/%m/%Y", "%Y-%m-%d", "ISO8601"'
            )
        fechas = _texto_a_datetime(serie, date_format)

    return _reportar(serie, fechas, "fecha", errores)


def _texto_a_datetime(serie: pl.Series, date_format: str) -> pl.Series:
    """Con hora si el formato la trae; si no, a medianoche. `ISO8601` acepta ambas."""
    con_hora = _ISO8601 if date_format == "ISO8601" else (date_format,)
    solo_fecha = "%Y-%m-%d" if date_format == "ISO8601" else date_format
    texto = pl.col("x")
    intentos = [texto.str.to_datetime(f, time_unit="us", strict=False) for f in con_hora]
    if not any(marca in solo_fecha for marca in ("%H", "%I", "%T", "%R", "%s")):
        intentos = [
            *(intentos if date_format == "ISO8601" else []),
            texto.str.to_date(solo_fecha, strict=False).cast(pl.Datetime("us")),
        ]
    return serie.to_frame("x").select(pl.coalesce(intentos)).to_series()


def format_datetime(
    df: pl.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errores: Errores = "error",
) -> pl.DataFrame:
    """Convierte columnas a fecha y hora, **conservando la hora**.

    - `date_format`: obligatorio en columnas de texto (`"%d/%m/%Y"`, `"ISO8601"`…).
    - `timestamp_unit`: obligatorio en columnas numéricas — `"ms"`, `"s"` o `"excel"`.
    - `errores`: `"error"` (por defecto) lanza; `"nulo"` deja null y avisa.
    """
    return _convertir(df, columns, lambda s: _a_datetime(s, date_format, timestamp_unit, errores))


def format_dates(
    df: pl.DataFrame,
    columns: list[str],
    date_format: str | None = None,
    timestamp_unit: TimestampUnit | None = None,
    errores: Errores = "error",
) -> pl.DataFrame:
    """Igual que `format_datetime`, pero **descartando la hora** (queda `Date`)."""
    return _convertir(
        df, columns, lambda s: _a_datetime(s, date_format, timestamp_unit, errores).dt.date()
    )


def _a_numero(serie: pl.Series, decimal: Decimal) -> pl.Series:
    """Texto listo para `cast`: sin espacios y con punto decimal (null si el formato no cuadra)."""
    if decimal not in (".", ","):
        raise ValueError('decimal debe ser "." o ","')
    if serie.dtype != pl.String:
        return serie
    texto = serie.str.strip_chars()
    if decimal == ",":
        # 1.234.567,89 → 1234567.89. El punto solo se quita si separa miles: "1.5" no es 15.
        valido = texto.str.contains(r"^[+-]?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?$")
        limpio = texto.str.replace_all(".", "", literal=True).str.replace(",", ".", literal=True)
        texto = limpio.to_frame("x").select(pl.when(valido).then(pl.col("x"))).to_series()
    return texto


def format_int(
    df: pl.DataFrame, columns: list[str], decimal: Decimal = ".", errores: Errores = "error"
) -> pl.DataFrame:
    """Convierte columnas a entero (`Int64`). Un valor con decimales no convierte.

    Los identificadores (cédulas, códigos) son texto: no los pases por aquí.
    """

    def convertir(serie: pl.Series) -> pl.Series:
        numero = _a_numero(serie, decimal)
        if numero.dtype == pl.String:
            numero = numero.str.replace(r"\.0*$", "")  # "2.0" es entero; "1.5" no
        elif numero.dtype.is_float():
            entero = numero.is_finite() & (numero.floor() == numero)
            numero = numero.to_frame("x").select(pl.when(entero).then(pl.col("x"))).to_series()
        return _reportar(serie, numero.cast(pl.Int64, strict=False), "entero", errores)

    return _convertir(df, columns, convertir)


def format_flt(
    df: pl.DataFrame, columns: list[str], decimal: Decimal = ".", errores: Errores = "error"
) -> pl.DataFrame:
    """Convierte columnas a decimal (`Float64`).

    Con `decimal=","` lee el formato colombiano: `1.234,56` → `1234.56`.
    """
    return _convertir(
        df,
        columns,
        lambda s: _reportar(
            s, _a_numero(s, decimal).cast(pl.Float64, strict=False), "decimal", errores
        ),
    )

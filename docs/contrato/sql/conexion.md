# SQL: conectarse a cada motor

## Credenciales separadas por motor

**Cada motor de base de datos tiene su propio grupo de variables en el `.env`, con un prefijo que lo nombra directamente** — nunca genéricas ni compartidas entre motores, y **nunca un prefijo genérico tipo `DB_`**. Así dos motores conviven sin pisarse y cada engine lee solo lo suyo:

| Motor | Prefijo | Variables |
|---|---|---|
| PostgreSQL | `PG_` | `PG_HOST`, `PG_PORT`, `PG_NAME`, `PG_USER`, `PG_PASSWORD` |
| SQL Server | `MSSQL_` | `MSSQL_HOST`, `MSSQL_PORT`, `MSSQL_NAME`, `MSSQL_USER`, `MSSQL_PASSWORD` |
| Túnel SSH | `SSH_` | `SSH_HOST`, `SSH_PORT`, `SSH_USER`, `SSH_PASSWORD` — grupo aparte, solo cuando el motor va por túnel |

Y en `src/db/connection.py`, **un engine por motor con nombre propio**: `get_engine_postgres()`, `get_engine_mssql()`, etc. Nunca un `get_engine()` genérico que mezcle orígenes.

> **`NAME` y `PORT` son opcionales.** En PostgreSQL y Oracle, `URL.create()` omite los `None` sin problema. **SQL Server
> es la excepción:** sin `NAME` (típico contra un **DataWarehouse** sin fijar base), `URL.create()` con `mssql+pyodbc` cae en
> la heurística DSN del conector (`"host" in keys and "database" not in keys`), descarta el `DRIVER=` y falla con **`IM002`**.
> Ni `database=None` ni `database=""` lo evitan. Y `odbc_connect` tampoco es fiable: SQLAlchemy 2.0 le aplica `unquote_plus`
> (un `+` en la contraseña se vuelve espacio) y 2.1 ya no, así que el truco que sirve en una versión rompe la otra. Por eso
> SQL Server le entrega el string ODBC **directo a pyodbc** con `creator=` (ver Caso A). Sin `DATABASE`, SQL Server usa la
> base **por defecto del login**. *(Verificado contra SQL Server 2022 real, Driver 17, SQLAlchemy 2.0 y 2.1.)*

## Dialecto y driver por motor

| Motor | Dialecto SQLAlchemy | Paquete (`uv add` / `requirements.txt`) | System deps (Dockerfile) |
|---|---|---|---|
| **SQL Server** | `mssql+pyodbc` | `pyodbc` | `unixodbc-dev` + `msodbcsql17` (repo Microsoft, vía keyring en Debian 12) |
| **PostgreSQL** | `postgresql+psycopg` | `psycopg[binary]` | ninguna con `[binary]`; `libpq-dev` solo si compila de fuente |
| **Oracle** | `oracle+oracledb` | `oracledb` | ninguna en modo *thin*; Oracle Instant Client (+`libaio1`) en modo *thick* |

> La plantilla de análisis trae los tres motores **listos y apagados**: cada función carga su driver al usarla. Para usar uno, agregar su grupo (`mssql`, `postgres`, `oracle`) a `default-groups` en `pyproject.toml`, llenar sus variables en `.env` y correr `bash init.sh`. Con `mssql`, además Rebuild Container (el driver ODBC va en la imagen).

## Dos casos de conexión

**Caso A — Conexión directa.** El motor es alcanzable directamente (SQL Server en la red, o un Postgres sin túnel).
- **PostgreSQL / Oracle:** `URL.create()`, que escapa solo usuario, contraseña y parámetros, y omite `NAME`/`PORT` cuando son `None`.
- **SQL Server:** el string ODBC exacto, entregado a pyodbc con `creator=` (por la heurística DSN de arriba). SQLAlchemy sigue manejando el pool y `pd.read_sql`, pero **nunca toca el string**, así que no depende de la versión. Cada valor va citado `{…}` duplicando `}`.
```python
import pyodbc
from sqlalchemy import create_engine

def _odbc_value(v):                      # {…} duplicando "}" → ";", "}", "=" y "+" no rompen el string
    return "{" + str(v).replace("}", "}}") + "}"

# SQL Server (pyodbc): sin DATABASE = base por defecto del login.
server = config.MSSQL_HOST + (f",{config.MSSQL_PORT}" if config.MSSQL_PORT else "")
parts = [f"DRIVER={_odbc_value(config.MSSQL_DRIVER)}", f"SERVER={server}",
         f"UID={_odbc_value(config.MSSQL_USER)}", f"PWD={_odbc_value(config.MSSQL_PASSWORD)}"]
if config.MSSQL_NAME:
    parts.append(f"DATABASE={_odbc_value(config.MSSQL_NAME)}")
conn_str = ";".join(parts)
engine = create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(conn_str))

# Postgres directo: URL.create("postgresql+psycopg", username=..., password=..., host=..., port=..., database=...)
```

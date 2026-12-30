# SQL: connecting to each engine

## Separate credentials per engine

**Each database engine has its own group of variables in `.env`, with a prefix that names it directly** — never generic or shared between engines, and **never a generic prefix like `DB_`**. This way two engines coexist without overwriting each other and each one reads only its own:

| Engine | Prefix | Variables |
|---|---|---|
| PostgreSQL | `PG_` | `PG_HOST`, `PG_PORT`, `PG_NAME`, `PG_USER`, `PG_PASSWORD` |
| SQL Server | `MSSQL_` | `MSSQL_HOST`, `MSSQL_PORT`, `MSSQL_NAME`, `MSSQL_USER`, `MSSQL_PASSWORD` |
| SSH tunnel | `SSH_` | `SSH_HOST`, `SSH_PORT`, `SSH_USER`, `SSH_PASSWORD` — separate group, only when the engine goes through a tunnel |

And in `src/db/connection.py`, **one SQLAlchemy engine per database, with its own name**: `get_engine_postgres()`, `get_engine_mssql()`, etc. Never a generic `get_engine()` that mixes origins.

> **`NAME` and `PORT` are optional.** In PostgreSQL and Oracle, `URL.create()` omits `None` values without trouble. **SQL Server
> is the exception:** without `NAME` (typical against a **DataWarehouse** with no fixed database), `URL.create()` with `mssql+pyodbc`
> falls into the connector's DSN heuristic (`"host" in keys and "database" not in keys`), drops the `DRIVER=` and fails with
> **`IM002`**. Neither `database=None` nor `database=""` avoids it. And `odbc_connect` is not reliable either: SQLAlchemy 2.0 applies
> `unquote_plus` to it (a `+` in the password becomes a space) and 2.1 no longer does, so the trick that works in one version breaks
> the other. That is why SQL Server hands the ODBC string **straight to pyodbc** with `creator=` (see Case A). Without `DATABASE`,
> SQL Server uses the **login's default** database. *(Verified against a real SQL Server 2022, Driver 17, SQLAlchemy 2.0 and 2.1.)*

## Dialect and driver per engine

| Engine | SQLAlchemy dialect | Package (`uv add` / `requirements.txt`) | System deps (Dockerfile) |
|---|---|---|---|
| **SQL Server** | `mssql+pyodbc` | `pyodbc` | `unixodbc-dev` + `msodbcsql17` (Microsoft repo, via keyring on Debian 12) |
| **PostgreSQL** | `postgresql+psycopg` | `psycopg[binary]` | none with `[binary]`; `libpq-dev` only if it compiles from source |
| **Oracle** | `oracle+oracledb` | `oracledb` | none in *thin* mode; Oracle Instant Client (+`libaio1`) in *thick* mode |

> The analytics template has the three engines **ready and off**: each function loads its driver when used. To use one, add its group (`mssql`, `postgres`, `oracle`) to `default-groups` in `pyproject.toml`, fill in its variables in `.env` and run `bash init.sh`. With `mssql`, also Rebuild Container (the ODBC driver is in the image).

## Two connection cases

**Case A — Direct connection.** The engine is directly reachable (SQL Server on the network, or a Postgres without a tunnel).
- **PostgreSQL / Oracle:** `URL.create()`, which escapes user, password and parameters on its own, and omits `NAME`/`PORT` when they are `None`.
- **SQL Server:** the exact ODBC string, handed to pyodbc with `creator=` (because of the DSN heuristic above). SQLAlchemy still manages the pool and `pd.read_sql`, but **never touches the string**, so it does not depend on the version. Each value is quoted `{…}`, doubling `}`.
```python
import pyodbc
from sqlalchemy import create_engine

def _odbc_value(v):                      # {…} doubling "}" → ";", "}", "=" and "+" don't break the string
    return "{" + str(v).replace("}", "}}") + "}"

# SQL Server (pyodbc): no DATABASE = the login's default database.
server = config.MSSQL_HOST + (f",{config.MSSQL_PORT}" if config.MSSQL_PORT else "")
parts = [f"DRIVER={_odbc_value(config.MSSQL_DRIVER)}", f"SERVER={server}",
         f"UID={_odbc_value(config.MSSQL_USER)}", f"PWD={_odbc_value(config.MSSQL_PASSWORD)}"]
if config.MSSQL_NAME:
    parts.append(f"DATABASE={_odbc_value(config.MSSQL_NAME)}")
conn_str = ";".join(parts)
engine = create_engine("mssql+pyodbc://", creator=lambda: pyodbc.connect(conn_str))

# Direct Postgres: URL.create("postgresql+psycopg", username=..., password=..., host=..., port=..., database=...)
```

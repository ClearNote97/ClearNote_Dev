# SQL from Python

> My **code standard** for connecting to SQL, independent of the container. **It applies only if the project is SQL**
> (Axis 2 of [practices](./practices.md)). Read this page and open only the detail you need.
>
> **The paths and prefixes are those of the analytics template.** In the applications template, the project's own database already has
> its connection (`src/database/connection.py`, `DB_*` variables, SQLModel): there, this topic applies only when reading an
> external database.

The way I work with SQL from Python is always the same, **only with SQLAlchemy** (no ORM, no manual drivers on the side):

1. **Credentials in `.env`** → read by `src/config/config.py` with `python-dotenv` (`load_dotenv()` + `os.getenv`), exposed as module constants.
2. **Engine factory in `src/db/connection.py`** → one `get_engine…()` function per database product returns the SQLAlchemy engine: with `sqlalchemy.engine.URL.create()` in PostgreSQL and Oracle, and with `creator=` in SQL Server (see [connection](./sql/connection.md)). One per data origin. Connection code is **code**, so it lives in `src/`, **not** in `data/`.
3. **Queries live in `.sql` files** (in `data/sql/`), never embedded in Python code. `data/sql/` contains **only `.sql`** (data), never Python modules.
4. **Execution with pandas** → `pd.read_sql`, with values always **bound** (Mode B of [queries](./sql/queries.md)), never pasted into the text.

| You are going to… | Open |
|---|---|
| Set up credentials, the driver or the connection to a database engine | [connection.md](./sql/connection.md) |
| Connect through a bridge server | [ssh-tunnel.md](./sql/ssh-tunnel.md) |
| Write, parameterize or name a query | [queries.md](./sql/queries.md) |
| Operate tables loaded by a scheduled job | [jobs.md](./sql/jobs.md) |

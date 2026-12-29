# SQL desde Python

> Mi **estándar de código** para conectar a SQL, independiente del contenedor. **Solo aplica si el proyecto es SQL**
> (Eje 2 de [prácticas](./practicas.md)). Lee esta página y abre solo el detalle que necesites.

Mi forma de trabajar SQL desde Python es siempre la misma, **solo con SQLAlchemy** (sin ORM, sin drivers manuales por fuera):

1. **Credenciales en `.env`** → las lee `src/config/config.py` con `python-dotenv` (`load_dotenv()` + `os.getenv`), expuestas como constantes de módulo.
2. **Fábrica de engine en `src/db/connection.py`** → una función `get_engine…()` por motor devuelve el engine: con `sqlalchemy.engine.URL.create()` en PostgreSQL y Oracle, y con `creator=` en SQL Server (ver [conexión](./sql/conexion.md)). Un motor por origen de datos. El código de conexión es **código**, por eso vive en `src/`, **no** en `data/`.
3. **Las consultas viven en archivos `.sql`** (en `data/sql/`), nunca embebidas en el código Python. `data/sql/` contiene **solo `.sql`** (dato), nunca módulos Python.
4. **Ejecución con pandas** → `pd.read_sql`, con los valores siempre **enlazados** (Modo B de [consultas](./sql/consultas.md)), nunca pegados en el texto.

| Vas a… | Abre |
|---|---|
| Configurar credenciales, driver o la conexión a un motor | [conexion.md](./sql/conexion.md) |
| Conectarte por un servidor puente | [tunel-ssh.md](./sql/tunel-ssh.md) |
| Escribir, parametrizar o nombrar una consulta | [consultas.md](./sql/consultas.md) |
| Operar tablas que carga un job programado | [jobs.md](./sql/jobs.md) |

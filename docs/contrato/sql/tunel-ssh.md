# SQL: conexión por túnel SSH

**Caso B — Conexión vía túnel SSH.** El motor solo es alcanzable a través de un servidor puente. Se agrega el grupo `SSH_*` ([credenciales](./conexion.md)) y la fábrica **abre el túnel** antes de crear el engine, que apunta a `127.0.0.1:<puerto_local>`. Devuelve **`(engine, tunnel)`**: el túnel debe seguir abierto mientras uses el engine y se cierra con `tunnel.stop()` al final.
```python
engine, tunnel = get_engine_postgres()   # abre túnel SSH + crea el engine
query = open("../data/sql/mi_consulta.sql", encoding="utf-8").read()
df = pd.read_sql(query, engine)
tunnel.stop()   # cerrar el túnel al terminar
```

**Dependencia y build del Caso B (frágil — deuda conocida):**
- Requiere `sshtunnel` (que arrastra `paramiko`, `cryptography`, `cffi`). Si el build falla por falta de wheels (p. ej. Python muy nuevo como 3.14), agregar al Dockerfile: `libffi-dev`, `libssl-dev`, y si `cryptography` compila desde fuente, `rustc`/`cargo`.
- **Shim de compatibilidad obligatorio:** `sshtunnel 0.4.0` referencia `paramiko.DSSKey`, eliminado en `paramiko` 3.x → `AttributeError`. Antes de crear el túnel, en `src/db/connection.py`:
  ```python
  import paramiko
  if not hasattr(paramiko, "DSSKey"):
      paramiko.DSSKey = paramiko.RSAKey   # inocuo: auth por contraseña, no DSA
  ```
  y pasar `allow_agent=False` al `SSHTunnelForwarder` (auth solo-password, determinista).
- ⚠️ **DEUDA CONOCIDA:** `sshtunnel` está **sin mantenimiento activo** y por eso arrastra estos parches. Es una dependencia **candidata a reemplazar** por una alternativa mantenida. **Pendiente de resolver** — cuando se decida abordarlo, se investiga el reemplazo y se actualiza esta sección.

# SQL: connecting through an SSH tunnel

**Case B — Connection via SSH tunnel.** The engine is reachable only through a bridge server. Add the `SSH_*` group ([credentials](./connection.md)) and the factory **opens the tunnel** before creating the engine, which points to `127.0.0.1:<local_port>`. It returns **`(engine, tunnel)`**: the tunnel must stay open while you use the engine and is closed with `tunnel.stop()` at the end.
```python
engine, tunnel = get_engine_postgres()   # opens the SSH tunnel + creates the engine
query = open("../data/sql/my_query.sql", encoding="utf-8").read()
df = pd.read_sql(query, engine)
tunnel.stop()   # close the tunnel when finished
```

**Case B dependency and build (fragile — known debt):**
- Requires `sshtunnel` (which pulls in `paramiko`, `cryptography`, `cffi`). If the build fails for lack of wheels (e.g. a very new Python such as 3.14), add to the Dockerfile: `libffi-dev`, `libssl-dev`, and if `cryptography` compiles from source, `rustc`/`cargo`.
- **Mandatory compatibility shim:** `sshtunnel 0.4.0` references `paramiko.DSSKey`, removed in `paramiko` 3.x → `AttributeError`. Before creating the tunnel, in `src/db/connection.py`:
  ```python
  import paramiko
  if not hasattr(paramiko, "DSSKey"):
      paramiko.DSSKey = paramiko.RSAKey   # harmless: password auth, not DSA
  ```
  and pass `allow_agent=False` to `SSHTunnelForwarder` (password-only auth, deterministic).
- ⚠️ **KNOWN DEBT:** `sshtunnel` is **not actively maintained** and that is why it carries these patches. It is a dependency that is a **candidate for replacement** by a maintained alternative. **Pending** — when we decide to tackle it, the replacement is researched and this section is updated.

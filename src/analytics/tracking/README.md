# src/analytics/tracking — Seguimiento de experimentos

Guarda cada corrida de un modelo para poder repetirla: código, datos, parámetros, semilla y resultado, **también las malas**
([CB-034](../../../docs/estandar/reglas/CB-034.md)). Las corridas de los pipelines se auditan aparte, en `admin.job_run` /
`job_step`.

## Encender MLflow (opcional)

Es el cuaderno de los experimentos. Para dos o tres pruebas basta una tabla; enciéndelo cuando haya que comparar muchas.
Necesita la base de datos encendida (`COMPOSE_PROFILES=db`), unos 420 MB de memoria y 2 GB de disco. No es parte de la
aplicación: a producción va el modelo ya entrenado, no este servicio.

1. **Descomenta** en `docker-compose.yml` el servicio `mlflow` y el secreto `mlflow_password`, y en `requirements.txt`, `mlflow`.
2. **Crea su cuenta y su base**, desde la raíz del proyecto y fuera del contenedor. La cuenta es propia: MLflow no usa la del
   administrador ([CB-022](../../../docs/estandar/reglas/CB-022.md)).

   ```bash
   openssl rand -hex 24 > secrets/mlflow_password.txt
   printf "CREATE ROLE mlflow LOGIN PASSWORD '%s';\nCREATE DATABASE mlflow_db OWNER mlflow;\n" "$(cat secrets/mlflow_password.txt)" \
     | docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
   docker compose up -d mlflow
   ```

3. **Instala** la librería dentro del contenedor y abre <http://localhost:5000>. En un proyecto nuevo, `bash init.sh`; si ya existe
   `pyproject.toml`, `uv add -r requirements.txt` (ahí `init.sh` ya no lee `requirements.txt`).

En el código, `MLFLOW_TRACKING_URI` ya apunta al servicio:

```python
with mlflow.start_run():
    mlflow.log_params({"semilla": 7, "profundidad": 4})
    mlflow.set_tags({"fecha_de_corte": "2026-03-31", "version_del_codigo": commit})
    mlflow.log_metric("casos_que_se_escapan", 12)
```

- **Sin datos reales de personas** en los ejemplos que MLflow guarda con el modelo ([CB-025](../../../docs/estandar/reglas/CB-025.md)).
- **Entra en los respaldos:** la base `mlflow_db` y `data/storage/mlmodels/` no van a git.
- **No vigila un modelo en uso** ([CB-036](../../../docs/estandar/reglas/CB-036.md)): guarda las medidas, pero comparar y avisar se
  programa aparte. Si son muchas columnas, existe Evidently, una librería que compara los datos nuevos con los de entrenamiento.

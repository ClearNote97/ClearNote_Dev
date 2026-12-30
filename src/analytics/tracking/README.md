# src/analytics/tracking — Experiment tracking

Saves every model run so it can be repeated: code, data, parameters, seed and result, **including the bad ones**
([CB-034](../../../docs/standard/rules/CB-034.md)). Pipeline runs are audited separately, in `admin.job_run` /
`job_step`.

## Turn on MLflow (optional)

It is the notebook for your experiments. For two or three tests a table is enough; turn it on when there are many to
compare. It needs the database turned on (`COMPOSE_PROFILES=db`), about 420 MB of memory and 2 GB of disk. It is not part
of the application: what goes to production is the trained model, not this service.

1. **Uncomment** the `mlflow` service and the `mlflow_password` secret in `docker-compose.yml`, and `mlflow` in
   `requirements.txt`.
2. **Create its account and its database**, from the project root and outside the container. It has its own account:
   MLflow does not use the administrator's ([CB-022](../../../docs/standard/rules/CB-022.md)).

   ```bash
   openssl rand -hex 24 > secrets/mlflow_password.txt
   printf "CREATE ROLE mlflow LOGIN PASSWORD '%s';\nCREATE DATABASE mlflow_db OWNER mlflow;\n" "$(cat secrets/mlflow_password.txt)" \
     | docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
   docker compose up -d mlflow
   ```

3. **Install** the library inside the container and open <http://localhost:5000>. In a new project, `bash init.sh`; if
   `pyproject.toml` already exists, `uv add -r requirements.txt` (at that point `init.sh` no longer reads `requirements.txt`).

In the code, `MLFLOW_TRACKING_URI` already points to the service:

```python
with mlflow.start_run():
    mlflow.log_params({"seed": 7, "depth": 4})
    mlflow.set_tags({"cutoff_date": "2026-03-31", "code_version": commit})
    mlflow.log_metric("missed_cases", 12)
```

- **No real data about people** in the examples that MLflow saves with the model
  ([CB-025](../../../docs/standard/rules/CB-025.md)).
- **Include it in the backups:** the `mlflow_db` database and `data/storage/mlmodels/` do not go to git.
- **It does not monitor a model in use** ([CB-036](../../../docs/standard/rules/CB-036.md)): it stores the measurements, but
  comparing and alerting are programmed separately. If there are many columns, there is Evidently, a library that compares
  new data with the training data.

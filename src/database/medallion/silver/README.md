# medallion/silver — Limpieza y estandarización

Bronze normalizado a **conceptos canónicos**: tipos, llaves, deduplicación, mapeos.

- **`procedures/`** — SPs inter-capa (bronze→silver). *(Créalo cuando lo necesites.)*

Si una validación falla, la carga se detiene. Apartar filas y seguir es una decisión anotada, con su motivo y su conteo
([CB-015](../../../../docs/estandar/reglas/CB-015.md)).

# tests/ — Verificación (el gate)

Nada se da por bueno sin pasar por aquí. Todo bug corregido lleva primero un test que lo reproduce.
Cubrir siempre: **happy path + edge cases + estado vacío**.

| Carpeta o archivo | Rol |
|---|---|
| `test_estructura.py` | Hipermodularidad: tamaño de archivos y clases. `HEREDADOS` es la lista de lo que solo puede encogerse. |
| `test_contrato.py` | `README_AGENTS.md` y `docs/contrato/`: enlaces, tamaño y que las reglas de siempre estén a la vista. |
| `test_estandar.py` | `docs/estandar/`: sin enlaces rotos, reglas sueltas ni archivos largos. |
| `test_capas.py` | Las capas de `src/` van en una sola dirección. |
| `backend/` | Tests de la API, servicios y casos de uso. |
| `frontend/` | Tests de la interfaz. |
| `database/` | Tests de modelos, repositorios, migraciones y gobernanza. |
| `analytics/` | Tests de la lógica analítica. |
| `acceptance/` | Tests de aceptación **por feature**, contra el `spec.md` correspondiente. |
| `utils/` | Tests de las utilidades de `src/utils` (Polars). |

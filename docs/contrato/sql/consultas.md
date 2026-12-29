# SQL: escribir y ejecutar consultas

## Dos maneras de llamar el `.sql`

**Modo A — SQL crudo (sin tocar):** leo el archivo y lo ejecuto tal cual, sin modificar nada.
```python
query = open("../data/sql/mi_consulta.sql", encoding="utf-8").read()
df = pd.read_sql(query, engine)
```

**Modo B — SQL parametrizado:** el `.sql` trae marcadores `:nombre` y los valores viajan **aparte** del texto (parámetros enlazados). Nunca `.format()`, `.replace()` ni f-strings para meter un valor: un apóstrofo (`O'Higgins`) rompe la consulta y un texto malicioso la reescribe.
```python
from sqlalchemy import bindparam, text

# data/sql/ventas.sql:  SELECT ... WHERE ano = :ano AND id_sede IN :ids_sede
query = text(open("../data/sql/ventas.sql", encoding="utf-8").read())
query = query.bindparams(bindparam("ids_sede", expanding=True))   # solo para las listas

df = pd.read_sql(query, engine, params={"ano": 2026, "ids_sede": [101, 102, 103]})
```
La plantilla de análisis ya lo trae hecho: `consultar("ventas.sql", engine, ano=2026, ids_sede=[101, 102, 103])` (`src/db/consultas.py`).

> **Lo que no se puede enlazar** son los nombres de tabla o columna. Si uno debe variar, se elige de una lista cerrada escrita en el código; nunca llega de afuera.

## Catálogo de consultas: un `.sql` por propósito

Toda consulta vive en `data/sql/` como archivo `.sql` independiente, **nunca embebida en Python** (ni f-strings, ni triple-quoted). El SQL es *dato*, no código incrustado: Python solo lo lee, lo ejecuta con `pd.read_sql` y mueve el resultado.

1. **Fuente única.** Toda consulta en `data/sql/*.sql`. Cero SQL embebido en `.py`.
2. **Un archivo, un propósito.** Cada `.sql` resuelve **una** intención completa. Dos intenciones → dos archivos; nada de un mega-`.sql` con todo.
3. **Nombre autodescriptivo.** El nombre dice **qué hace** (acción + objeto), no el nombre de una tabla ni un correlativo opaco. `snake_case`, minúsculas, `.sql` (ej: `listar_vistas_y_esquemas.sql`). Listar `data/sql/` revela el repertorio completo **sin abrir un solo archivo**.
4. **Parámetros enlazados.** Si la consulta varía, marcador `:nombre` y el valor en `params` (Modo B); nunca se pega en el texto.
5. **UTF-8 y un statement por archivo** (salvo que el propósito mismo sea un lote).
6. **(Opcional, al crecer)** agrupar por fase en subcarpetas: `data/sql/descubrimiento/`, `data/sql/extraccion/`.
7. **Consistencia de idioma en los nombres:** elegir un idioma para el catálogo y sostenerlo (no mezclar `listar_vistas` con `extract_views`).

**Por qué:** trazabilidad y revisión por *diff*, reutilización, separación limpia criterio↔ejecución, y —clave en migraciones— **el `.sql` ES el entregable repunteable**: se cambia la fuente dentro del archivo sin tocar Python.

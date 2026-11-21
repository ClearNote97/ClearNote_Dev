# `infra/deploy/` — desplegar a un servidor

Lo necesario para llevar la app a un entorno real (pruebas o producción). Lo de desarrollo vive en el
`docker-compose.yml` de la raíz; aquí va lo que cambia al desplegar.

| Pieza | Para qué |
|---|---|
| `docker-compose.prod.yml` | Servicios de producción: sin montajes de código, sin puertos de depuración, con reinicio automático |
| `proxy/` | Configuración del proxy inverso (TLS, dominios, cabeceras) |
| `deploy.sh` / `rollback.sh` | Desplegar una versión fijada y volver a la anterior |
| `CHECKLIST.md` | Qué se verifica antes y después de cada despliegue |

**Reglas:**

- **Ningún secreto aquí.** Los valores salen del `.env` del servidor o de su gestor de secretos; en el repo
  solo va la **referencia** por nombre.
- **Se despliega una versión fijada** (etiqueta o commit), nunca «lo último».
- `APP_ENV=prod` decide dónde viven los secretos (ver `src/database/connection.py`).
- Si el proyecto no se despliega a un servidor (por ejemplo, una app de escritorio), esta carpeta se borra.

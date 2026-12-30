# infra/ — Instalar y publicar

Lo que no es código de la aplicación, pero hace falta para correrla, entregarla o desplegarla: imágenes
propias, configuración de los servicios del `docker-compose` y empaquetado.

| Carpeta | Rol |
|---|---|
| `db/` | Imagen propia de PostgreSQL 18 con las extensiones de gobernanza (pgaudit, pg_cron). |
| `nginx/` | Configuración del reverse proxy, opcional. |
| `packaging/` | Distribuir el producto: paquete, ejecutable, instalador y notas de versión. |
| `deploy/` | Despliegue a un servidor: compose de producción, proxy, scripts de despliegue y vuelta atrás. |

> El `docker-compose.yml` (raíz) referencia estas piezas para **desarrollo**. Lo que cambia al llevar la
> app a un servidor vive en `deploy/`.

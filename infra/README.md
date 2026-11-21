# infra/ — Infraestructura (imágenes y config de servicios)

Definiciones de infraestructura que no son código de aplicación: imágenes propias y configuración
de los servicios del `docker-compose`.

| Carpeta | Rol |
|---|---|
| `db/` | Imagen propia de PostgreSQL 18 con las extensiones de gobernanza (pgaudit, pg_cron). |
| `deploy/` | Despliegue a un servidor: compose de producción, proxy, scripts de despliegue y vuelta atrás. |

> El `docker-compose.yml` (raíz) referencia estas piezas para **desarrollo**. Lo que cambia al llevar la
> app a un servidor vive en `deploy/`. La distribución como paquete o ejecutable va en `packaging/` (raíz).

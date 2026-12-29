# SQL: tablas materializadas y bitácora de jobs (estándar pendiente)

> _Solo aplica en proyectos SQL con tablas materializadas pobladas por jobs programados._

Las **tablas materializadas** no se resuelven al consultarse como las vistas: las puebla un **job programado** (p. ej. un SQL Agent job) que ejecuta su procedimiento de carga (TRUNCATE + INSERT dentro de `TRY/TRANSACTION`). Para operar y monitorear esas cargas adoptamos un estándar de **Ingeniería de Datos**:

- **Bitácora en tabla administrativa (capa Bronze/Silver):** se mantiene una tabla donde se escribe, por cada corrida de job, la **configuración del job**, la **fecha de ejecución**, la **hora de inicio** y la **hora de finalización**. Estándar **para todos los proyectos**, a implementar **cuando terminen todas las migraciones**.
- **Cada procedimiento de carga registra su corrida:** una fila al **iniciar** (estado `EN_CURSO`) y otra al **finalizar** (hora fin, filas afectadas, estado `EXITO`/`FALLO`), idealmente en `TRY/CATCH` para capturar también los fallos.
- **Por qué en la BD de negocio y no en el historial nativo del scheduler:** el historial nativo del Agent (`msdb`) suele exigir roles elevados (`SQLAgentReaderRole`/sysadmin) y **está restringido** para un login analítico (error 229 *EXECUTE denied*). Una bitácora en la propia capa de negocio la deja **legible por el login analítico**, sin depender del DBA.

> Definición formal y esquema/nombre a fijar en la documentación del proyecto (`docs/`), enlazando con la doctrina de jobs y de nombres de procedimientos.

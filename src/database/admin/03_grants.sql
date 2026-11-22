-- =============================================================================
-- 03_grants.sql — Grants + default privileges (idempotente)
-- =============================================================================
-- Matriz completa: docs/architecture/gobernanza-db.md
-- Los dueños (app_owner->app, data_owner->gold/bronze/silver, audit_owner->admin) ya tienen
-- control total por el AUTHORIZATION del schema (02). Aquí otorgamos a los NO-dueños.
-- Principio: empezar desde cero (revoke public) y otorgar EXPLÍCITO. Todo es idempotente.
-- =============================================================================

-- --- 0) Higiene: quitar permisos amplios de PUBLIC ---
REVOKE ALL ON SCHEMA public FROM PUBLIC;
-- Con TimescaleDB (su extensión vive en public), quien cree hipertablas necesita verla:
-- GRANT USAGE ON SCHEMA public TO data_owner, app_owner;

-- =============================================================================
-- SCHEMA app  (dueño: app_owner)
-- =============================================================================
GRANT USAGE ON SCHEMA app TO app_user, data_engineer;

-- app_user: DML completo (runtime; sujeto a RLS)
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES    IN SCHEMA app TO app_user;
GRANT USAGE, SELECT                  ON ALL SEQUENCES IN SCHEMA app TO app_user;  -- IDs autoincrementales

-- data_engineer: solo lectura de app (para ingerir a bronze)
GRANT SELECT ON ALL TABLES IN SCHEMA app TO data_engineer;

-- Tablas/secuencias FUTURAS heredan permisos solas (las crea app_owner en migraciones)
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT USAGE, SELECT ON SEQUENCES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  GRANT SELECT ON TABLES TO data_engineer;
ALTER DEFAULT PRIVILEGES FOR ROLE app_owner IN SCHEMA app
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

-- =============================================================================
-- SCHEMA gold  (dueño: data_owner) — lo consumen los lectores
-- =============================================================================
GRANT USAGE  ON SCHEMA gold TO read_external, read_internal, data_engineer, data_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA gold TO read_external, read_internal, data_engineer, data_analyst;

-- Objetos FUTUROS de gold heredan SELECT para los lectores y el equipo de datos
ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA gold
  GRANT SELECT ON TABLES TO read_external, read_internal, data_engineer, data_analyst;
ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA gold
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;

-- Nota data-team: data_engineer/data_analyst son miembros de data_owner SIN herencia (01).
--   * LEER: con los grants explícitos de este archivo, sujetos al RLS como cualquier lector.
--   * CREAR / ESCRIBIR el medallion: `SET ROLE data_owner` a propósito (en la app:
--     session.set_local_role). Así el dueño de cada objeto es data_owner y aplica el
--     default-privilege de arriba. Lo que no se otorga aquí, no se tiene "de regalo".

-- =============================================================================
-- SCHEMA bronze / silver (medallion) — descomentar junto con 02
-- =============================================================================
-- Sin herencia, estos grants son NECESARIOS para leer (ya no son opcionales):
-- GRANT USAGE  ON SCHEMA bronze, silver TO data_engineer, data_analyst;
-- GRANT SELECT ON ALL TABLES IN SCHEMA bronze TO data_engineer;
-- GRANT SELECT ON ALL TABLES IN SCHEMA silver TO data_engineer, data_analyst;
-- ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA bronze GRANT SELECT ON TABLES TO data_engineer;
-- ALTER DEFAULT PRIVILEGES FOR ROLE data_owner IN SCHEMA silver GRANT SELECT ON TABLES TO data_engineer, data_analyst;
--   (escribir en bronze/silver: SET ROLE data_owner, como arriba)

-- =============================================================================
-- SCHEMA admin: sin grants a terceros (solo audit_owner por AUTHORIZATION; db_admin superusuario).
-- =============================================================================

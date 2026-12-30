-- =============================================================================
-- 05_audit_triggers.sql — Three-part audit (idempotent)
-- =============================================================================
-- Run as SUPERUSER (like 00): it uses SET ROLE audit_owner and CREATE EVENT TRIGGER.
-- Doc: docs/architecture/db-governance.md (§ Audit)
--
-- Three records, three purposes (all in admin, append-only):
--   (a) admin.audit_log        -> DATA changes (app, row) with PII redacted. Monotemporal.
--   (b) admin.job_run/job_step -> EXECUTION of analytics (run -> child SPs).
--   (c) admin.governance_registry -> RULE changes (policies/grants/roles). Bitemporal, self-written.
-- Config: admin.pii_columns (bitemporal). Trigger: admin.fn_audit (SECURITY DEFINER, owner audit_owner).
-- =============================================================================

-- The admin objects are left in the hands of audit_owner (the "notary").
SET ROLE audit_owner;

-- --- PII config (bitemporal) ------------------------------------------------
CREATE TABLE IF NOT EXISTS admin.pii_columns (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  schema_name   text NOT NULL,
  table_name    text NOT NULL,
  column_name   text NOT NULL,
  strategy      text NOT NULL CHECK (strategy IN ('omit','mask','hash')),
  valid_from    timestamptz NOT NULL DEFAULT now(),   -- bitemporal: valid time
  valid_to      timestamptz,
  recorded_at   timestamptz NOT NULL DEFAULT now(),   -- bitemporal: transaction time
  superseded_at timestamptz
);

-- --- (a) audit_log: data changes (partitioned by month) ---------------------
CREATE TABLE IF NOT EXISTS admin.audit_log (
  audit_id    bigint GENERATED ALWAYS AS IDENTITY,
  occurred_at timestamptz NOT NULL DEFAULT now(),
  txid        bigint,
  layer       text NOT NULL DEFAULT 'app',
  event_type  text NOT NULL DEFAULT 'row',
  db_role     text,
  app_user_id uuid,
  tenant_id   uuid,
  schema_name text,
  table_name  text,
  operation   text,
  old_data    jsonb,
  new_data    jsonb,
  PRIMARY KEY (audit_id, occurred_at)          -- the PK includes the partition key
) PARTITION BY RANGE (occurred_at);
-- DEFAULT partition so that INSERTs work right away; pg_partman (06) creates the monthly ones.
CREATE TABLE IF NOT EXISTS admin.audit_log_default PARTITION OF admin.audit_log DEFAULT;

-- --- (b) job_run / job_step: analytics execution ----------------------------
CREATE TABLE IF NOT EXISTS admin.job_run (
  run_id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  layer        text,
  job_name     text NOT NULL,
  started_at   timestamptz NOT NULL DEFAULT now(),
  finished_at  timestamptz,
  status       text NOT NULL DEFAULT 'running',      -- running | success | failed
  triggered_by text                                  -- pg_cron | manual | prefect ...
);
CREATE TABLE IF NOT EXISTS admin.job_step (
  step_id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  run_id        bigint NOT NULL REFERENCES admin.job_run(run_id),
  sp_name       text NOT NULL,
  step_order    int,
  started_at    timestamptz NOT NULL DEFAULT now(),
  finished_at   timestamptz,
  status        text NOT NULL DEFAULT 'running',
  rows_affected bigint,
  error_message text                                 -- the failed step stands out with its message
);

-- --- (c) governance_registry: rule changes (bitemporal) ----------------------
CREATE TABLE IF NOT EXISTS admin.governance_registry (
  registry_id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  change_type     text,
  object_identity text,
  command_tag     text,
  actor           text,
  rule_snapshot   jsonb,                             -- the rule as it was left (policy, or RLS state)
  valid_from      timestamptz NOT NULL DEFAULT now(),
  valid_to        timestamptz,
  recorded_at     timestamptz NOT NULL DEFAULT now(),
  superseded_at   timestamptz
);

-- --- Append-only: the audit is not rewritten --------------------------------
-- audit_log: no UPDATE/DELETE/TRUNCATE (not even the superuser, unless it disables
--   the trigger on purpose: see the limit in the notes at the end).
-- governance_registry: it is bitemporal -> only ONE thing is allowed: CLOSING a current version
--   (superseded_at from NULL to a value, and valid_to if it had none yet). No rewriting or deleting.
-- Deleting old audit = partition retention (06 §A: DETACH + DROP), which keeps working.
CREATE OR REPLACE FUNCTION admin.forbid_mutation()
RETURNS trigger LANGUAGE plpgsql AS $fn$
BEGIN
  RAISE EXCEPTION '%.% is append-only: % blocked', TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP;
END $fn$;

CREATE OR REPLACE FUNCTION admin.allow_close_only()
RETURNS trigger LANGUAGE plpgsql AS $fn$
BEGIN
  IF TG_OP = 'UPDATE'
     AND OLD.superseded_at IS NULL AND NEW.superseded_at IS NOT NULL
     AND (OLD.valid_to IS NULL OR NEW.valid_to IS NOT DISTINCT FROM OLD.valid_to)
     AND (to_jsonb(NEW) - 'superseded_at' - 'valid_to') = (to_jsonb(OLD) - 'superseded_at' - 'valid_to')
  THEN
    RETURN NEW;                      -- closing the current version: allowed once
  END IF;
  RAISE EXCEPTION '%.% only allows closing a current version: % blocked',
    TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP;
END $fn$;

-- The audit_log partition(s) need their own TRUNCATE trigger: the parent's statement
-- trigger does NOT cover a direct `TRUNCATE admin.audit_log_<month>` (row triggers do propagate).
CREATE OR REPLACE FUNCTION admin.protect_partition(p_part regclass)
RETURNS void LANGUAGE plpgsql AS $fn$
BEGIN
  EXECUTE format('CREATE OR REPLACE TRIGGER trg_no_truncate BEFORE TRUNCATE ON %s
                  FOR EACH STATEMENT EXECUTE FUNCTION admin.forbid_mutation()', p_part);
END $fn$;

CREATE OR REPLACE TRIGGER trg_append_only BEFORE UPDATE OR DELETE ON admin.audit_log
  FOR EACH ROW EXECUTE FUNCTION admin.forbid_mutation();
CREATE OR REPLACE TRIGGER trg_no_truncate BEFORE TRUNCATE ON admin.audit_log
  FOR EACH STATEMENT EXECUTE FUNCTION admin.forbid_mutation();
SELECT admin.protect_partition('admin.audit_log_default');   -- and each monthly one that pg_partman creates (06 §A)

CREATE OR REPLACE TRIGGER trg_close_only BEFORE UPDATE OR DELETE ON admin.governance_registry
  FOR EACH ROW EXECUTE FUNCTION admin.allow_close_only();
CREATE OR REPLACE TRIGGER trg_no_truncate BEFORE TRUNCATE ON admin.governance_registry
  FOR EACH STATEMENT EXECUTE FUNCTION admin.forbid_mutation();

-- --- PII redaction: transforms a JSONB according to admin.pii_columns --------
CREATE OR REPLACE FUNCTION admin.redact(data jsonb, p_schema text, p_table text)
RETURNS jsonb LANGUAGE plpgsql STABLE AS $fn$
DECLARE r record; out jsonb := data;
BEGIN
  IF data IS NULL THEN RETURN NULL; END IF;
  FOR r IN
    SELECT column_name, strategy FROM admin.pii_columns
    WHERE schema_name = p_schema AND table_name = p_table AND superseded_at IS NULL  -- current version
  LOOP
    IF out ->> r.column_name IS NOT NULL OR (r.strategy = 'omit') THEN   -- an empty value has nothing to hide
      IF    r.strategy = 'omit' THEN out := out - r.column_name;
      ELSIF r.strategy = 'mask' THEN out := jsonb_set(out, ARRAY[r.column_name], '"***"');
      ELSIF r.strategy = 'hash' THEN
        out := jsonb_set(out, ARRAY[r.column_name],
                 to_jsonb('h:' || encode(sha256(convert_to(out ->> r.column_name, 'UTF8')), 'hex')));
      END IF;
    END IF;
  END LOOP;
  RETURN out;
END $fn$;

-- --- fn_audit: the data-change trigger (SECURITY DEFINER = the notary) -------
-- Row-level INSERT/UPDATE/DELETE. (TRUNCATE needs a separate statement trigger; see note.)
CREATE OR REPLACE FUNCTION admin.fn_audit()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = admin, pg_temp AS $fn$
DECLARE v_old jsonb; v_new jsonb;
BEGIN
  IF    TG_OP = 'INSERT' THEN v_new := admin.redact(to_jsonb(NEW), TG_TABLE_SCHEMA, TG_TABLE_NAME);
  ELSIF TG_OP = 'UPDATE' THEN v_old := admin.redact(to_jsonb(OLD), TG_TABLE_SCHEMA, TG_TABLE_NAME);
                              v_new := admin.redact(to_jsonb(NEW), TG_TABLE_SCHEMA, TG_TABLE_NAME);
  ELSIF TG_OP = 'DELETE' THEN v_old := admin.redact(to_jsonb(OLD), TG_TABLE_SCHEMA, TG_TABLE_NAME);
  END IF;

  INSERT INTO admin.audit_log
    (txid, layer, event_type, db_role, app_user_id, tenant_id,
     schema_name, table_name, operation, old_data, new_data)
  VALUES
    (txid_current(), 'app', 'row', session_user,
     nullif(current_setting('app.current_user_id', true), '')::uuid,
     admin.current_tenant(),
     TG_TABLE_SCHEMA, TG_TABLE_NAME, TG_OP, v_old, v_new);

  RETURN NULL;  -- AFTER trigger
END $fn$;

-- --- Helper to PLUG the audit into a table (idempotent) ----------------------
CREATE OR REPLACE FUNCTION admin.enable_audit(p_table regclass)
RETURNS void LANGUAGE plpgsql AS $fn$
BEGIN
  EXECUTE format('DROP TRIGGER IF EXISTS trg_audit ON %s', p_table);
  EXECUTE format('CREATE TRIGGER trg_audit AFTER INSERT OR UPDATE OR DELETE ON %s
                  FOR EACH ROW EXECUTE FUNCTION admin.fn_audit()', p_table);
END $fn$;
-- Usage (in the migration of each audited table): SELECT admin.enable_audit('app.sales');

-- --- Governance capture for the event triggers (SECURITY DEFINER) ------------
-- One function, two moments: ddl_command_end sees what is created or altered; sql_drop, what is
-- dropped (a policy also disappears when its table is dropped).
CREATE OR REPLACE FUNCTION admin.fn_governance_capture()
RETURNS event_trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = admin, pg_temp AS $fn$
BEGIN
  IF TG_EVENT = 'sql_drop' THEN
    INSERT INTO admin.governance_registry(change_type, object_identity, command_tag, actor)
    SELECT 'DROP POLICY', object_identity, TG_TAG, session_user
    FROM pg_event_trigger_dropped_objects() WHERE object_type = 'policy';
    RETURN;
  END IF;

  INSERT INTO admin.governance_registry(change_type, object_identity, command_tag, actor, rule_snapshot)
  SELECT d.command_tag, d.object_identity, d.command_tag, session_user,
         CASE d.classid
           WHEN 'pg_class'::regclass THEN
             (SELECT jsonb_build_object('rls_enabled', relrowsecurity, 'rls_forced', relforcerowsecurity)
              FROM pg_class WHERE oid = d.objid)
           WHEN 'pg_policy'::regclass THEN
             (SELECT jsonb_build_object('command', polcmd, 'permissive', polpermissive,
                       'roles', polroles::regrole[]::text[],
                       'using', pg_get_expr(polqual, polrelid), 'check', pg_get_expr(polwithcheck, polrelid))
              FROM pg_policy WHERE oid = d.objid)
         END
  FROM pg_event_trigger_ddl_commands() d;
END $fn$;

-- --- "Single pane" view ------------------------------------------------------
CREATE OR REPLACE VIEW admin.v_execution_timeline AS
  SELECT occurred_at AS ts, 'data'::text AS kind, layer,
         schema_name || '.' || table_name AS object, operation AS detail
  FROM admin.audit_log
  UNION ALL
  SELECT started_at, 'job_run', layer, job_name, status FROM admin.job_run
  UNION ALL
  SELECT js.started_at, 'job_step', NULL, js.sp_name, js.status FROM admin.job_step js;

-- Data operators, and the procedures owned by data_owner (06), write THEIR execution log.
GRANT USAGE ON SCHEMA admin TO data_engineer, data_analyst;
GRANT SELECT, INSERT, UPDATE ON admin.job_run, admin.job_step TO data_owner, data_engineer, data_analyst;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA admin TO data_owner, data_engineer, data_analyst;

RESET ROLE;  -- back to superuser: the event triggers require it, and the REVOKE also reaches functions
             -- of other owners (the subtree helper of the tenants module)

-- Admin functions: nobody runs them "by default" (PUBLIC). Only what is needed is granted:
-- table owners plug the audit into their own tables (enable_audit creates a trigger on
-- fn_audit, and creating the trigger requires EXECUTE on the function).
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA admin FROM PUBLIC;
GRANT  EXECUTE ON FUNCTION admin.enable_audit(regclass), admin.fn_audit() TO app_owner, data_owner;

-- --- Event triggers: write governance_registry on their own -------------------
-- NOTE: event triggers do NOT support CREATE/ALTER/DROP ROLE (roles are GLOBAL objects
-- of the cluster, not of the database) → they can NOT go in WHEN TAG (PostgreSQL rejects it:
-- "event triggers are not supported for CREATE ROLE"). Role changes are recorded by hand
-- in admin.governance_registry (or by the process that applies them under the 2-approver rule).
DROP EVENT TRIGGER IF EXISTS trg_governance;
CREATE EVENT TRIGGER trg_governance ON ddl_command_end
  WHEN TAG IN ('CREATE POLICY','ALTER POLICY','GRANT','REVOKE','ALTER TABLE')
  EXECUTE FUNCTION admin.fn_governance_capture();
DROP EVENT TRIGGER IF EXISTS trg_governance_drop;
CREATE EVENT TRIGGER trg_governance_drop ON sql_drop
  EXECUTE FUNCTION admin.fn_governance_capture();

-- =============================================================================
-- Notes / known debt (to not oversell):
--   * TRUNCATE: fn_audit is FOR EACH ROW (I/U/D). To audit TRUNCATE, add a separate FOR EACH
--     STATEMENT trigger (or record it through job_step in full reloads of gold).
--   * GRANT/REVOKE: PostgreSQL does not say which object or role they touched; only the command, who ran it
--     and when are recorded. The full statement is in the pgaudit log.
--   * Bitemporality: the columns are there; the logic to "close the previous version" (superseded_at/valid_to)
--     is implemented in the migration/process that manages each state table.
--   * Append-only has a limit: it protects against mistakes and against the application roles, NOT
--     against the administrator (a superuser can `ALTER TABLE ... DISABLE TRIGGER` and delete).
--     In regulated projects, also send the audit (pgaudit + audit_log) to external write-only
--     storage, outside the DBA's control (06 §D, OPS layer).
--   * job_run/job_step are NOT append-only on purpose: the pipeline updates their status and end.
-- =============================================================================

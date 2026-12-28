-- 01_roles_and_grants.sql
-- TCP scram migration, Stage B (amended design v2): create the four dedicated
-- LOGIN roles and their grants. NO passwords are set on any role — all four
-- authenticate by peer over the local socket via the lampy_local ident map
-- (see 02_pg_ident_additions.txt). The postgres role is untouched.
--
-- Run ONCE, as superuser via the socket:
--   psql -h /tmp -d postgres -f 01_roles_and_grants.sql
-- (The \c switches move between databases; role creation is global and the
-- DO guards make the whole file re-runnable.)
--
-- Authorship: Grok (structure + Gwen section), corrected by Muse:
-- Grok's draft read ai.vectorizer columns target_schema/target_table, which
-- DO NOT EXIST in pgai 0.12.1. Verified live columns: id, name,
-- source_schema, source_table, source_pk, trigger_name, queue_schema,
-- queue_table, queue_failed_table, config, disabled. The embedding
-- destination for source table X is X_embedding_store (table) +
-- X_embedding (view) in the source schema — verified in the live catalog.
-- The grant blocks below are driven by the real columns only.

-- =============================================================================
-- Role creation (global; safe to re-run)
-- =============================================================================
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pgai_rtheory_worker') THEN
    CREATE ROLE pgai_rtheory_worker LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pgai_bible_worker') THEN
    CREATE ROLE pgai_bible_worker LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'pgai_artifact_worker') THEN
    CREATE ROLE pgai_artifact_worker LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'gwen_training_runner') THEN
    CREATE ROLE gwen_training_runner LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
  END IF;
END $$;

-- =============================================================================
-- pgai worker grants — one section per database.
-- Per vectorizer row, the worker needs:
--   SELECT on the source table
--   SELECT/INSERT/UPDATE/DELETE on its queue table and queue_failed table
--   SELECT/INSERT/UPDATE/DELETE on <source>_embedding_store
--   SELECT on the <source>_embedding view
-- Plus, per database:
--   USAGE on schema ai and on each source schema
--   EXECUTE on all functions in schema ai (worker claim/process functions)
--   SELECT on ai.vectorizer, ai.vectorizer_status, ai.vectorizer_errors
--   INSERT/UPDATE/SELECT on ai.vectorizer_worker_process / _progress
-- ASSUMPTION (flagged by GPT's design as INCOMPLETE until Stage D's live
-- worker test): if the pgai 0.12.1 worker performs DDL (e.g. creating a
-- missing embedding store) or needs ownership-level rights on any object,
-- the Stage D functional test will surface it and grants are amended then —
-- under trust fallback, so a miss costs a retry, not an outage.
-- =============================================================================

\c rtheory
GRANT CONNECT ON DATABASE rtheory TO pgai_rtheory_worker;
DO $$
DECLARE r record;
BEGIN
  EXECUTE 'GRANT USAGE ON SCHEMA ai TO pgai_rtheory_worker';
  EXECUTE 'GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA ai TO pgai_rtheory_worker';
  EXECUTE 'GRANT SELECT ON ai.vectorizer, ai.vectorizer_status, ai.vectorizer_errors, ai._vectorizer_errors TO pgai_rtheory_worker';
  EXECUTE 'GRANT SELECT, INSERT, UPDATE, DELETE ON ai.vectorizer_worker_process, ai.vectorizer_worker_progress TO pgai_rtheory_worker';
  FOR r IN SELECT source_schema, source_table, queue_schema, queue_table, queue_failed_table FROM ai.vectorizer LOOP
    EXECUTE format('GRANT USAGE ON SCHEMA %I TO pgai_rtheory_worker', r.source_schema);
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_rtheory_worker', r.source_schema, r.source_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_rtheory_worker', r.queue_schema, r.queue_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_rtheory_worker', r.queue_schema, r.queue_failed_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_rtheory_worker', r.source_schema, r.source_table || '_embedding_store');
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_rtheory_worker', r.source_schema, r.source_table || '_embedding');
  END LOOP;
END $$;

\c bible
GRANT CONNECT ON DATABASE bible TO pgai_bible_worker;
DO $$
DECLARE r record;
BEGIN
  EXECUTE 'GRANT USAGE ON SCHEMA ai TO pgai_bible_worker';
  EXECUTE 'GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA ai TO pgai_bible_worker';
  EXECUTE 'GRANT SELECT ON ai.vectorizer, ai.vectorizer_status, ai.vectorizer_errors, ai._vectorizer_errors TO pgai_bible_worker';
  EXECUTE 'GRANT SELECT, INSERT, UPDATE, DELETE ON ai.vectorizer_worker_process, ai.vectorizer_worker_progress TO pgai_bible_worker';
  FOR r IN SELECT source_schema, source_table, queue_schema, queue_table, queue_failed_table FROM ai.vectorizer LOOP
    EXECUTE format('GRANT USAGE ON SCHEMA %I TO pgai_bible_worker', r.source_schema);
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_bible_worker', r.source_schema, r.source_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_bible_worker', r.queue_schema, r.queue_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_bible_worker', r.queue_schema, r.queue_failed_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_bible_worker', r.source_schema, r.source_table || '_embedding_store');
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_bible_worker', r.source_schema, r.source_table || '_embedding');
  END LOOP;
END $$;

\c artifact_ledger
GRANT CONNECT ON DATABASE artifact_ledger TO pgai_artifact_worker;
DO $$
DECLARE r record;
BEGIN
  EXECUTE 'GRANT USAGE ON SCHEMA ai TO pgai_artifact_worker';
  EXECUTE 'GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA ai TO pgai_artifact_worker';
  EXECUTE 'GRANT SELECT ON ai.vectorizer, ai.vectorizer_status, ai.vectorizer_errors, ai._vectorizer_errors TO pgai_artifact_worker';
  EXECUTE 'GRANT SELECT, INSERT, UPDATE, DELETE ON ai.vectorizer_worker_process, ai.vectorizer_worker_progress TO pgai_artifact_worker';
  FOR r IN SELECT source_schema, source_table, queue_schema, queue_table, queue_failed_table FROM ai.vectorizer LOOP
    EXECUTE format('GRANT USAGE ON SCHEMA %I TO pgai_artifact_worker', r.source_schema);
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_artifact_worker', r.source_schema, r.source_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_artifact_worker', r.queue_schema, r.queue_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_artifact_worker', r.queue_schema, r.queue_failed_table);
    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO pgai_artifact_worker', r.source_schema, r.source_table || '_embedding_store');
    EXECUTE format('GRANT SELECT ON TABLE %I.%I TO pgai_artifact_worker', r.source_schema, r.source_table || '_embedding');
  END LOOP;
END $$;

-- =============================================================================
-- Database: gwen_training — role gwen_training_runner (Grok's section,
-- verified: calc_jobs IS in schema public; the runner's own SQL is
-- SELECT/UPDATE on calc_jobs incl. FOR UPDATE SKIP LOCKED)
-- =============================================================================
\c gwen_training
GRANT CONNECT ON DATABASE gwen_training TO gwen_training_runner;
GRANT USAGE ON SCHEMA public TO gwen_training_runner;
GRANT SELECT, UPDATE ON TABLE public.calc_jobs TO gwen_training_runner;
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind = 'S' AND n.nspname = 'public' AND c.relname = 'calc_jobs_id_seq'
  ) THEN
    GRANT USAGE, SELECT ON SEQUENCE public.calc_jobs_id_seq TO gwen_training_runner;
  END IF;
END $$;

-- End of 01_roles_and_grants.sql

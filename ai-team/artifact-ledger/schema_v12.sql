-- Artifact Ledger schema v1.2 — memory tables (Kit's order 2026-12-23)
-- work_memories: append-only record of what each team member's tasks did
--   and found (written by their scheduled tasks at the end of every run).
-- personal_memories: each member's own recorded memories — self-descriptions,
--   preferences, reflections — in their own words where seeded.
BEGIN;

CREATE TABLE work_memories (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  actor_id    INT NOT NULL REFERENCES actors(id),
  task        TEXT NOT NULL,
  summary     TEXT NOT NULL,
  outcome     TEXT,
  related_artifact_id BIGINT REFERENCES artifacts(id),
  source      TEXT,
  recorded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_work_memories_actor ON work_memories(actor_id);
CREATE INDEX idx_work_memories_task  ON work_memories(task);

CREATE TABLE personal_memories (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  actor_id    INT NOT NULL REFERENCES actors(id),
  memory      TEXT NOT NULL,
  kind        TEXT,
  source      TEXT,
  recorded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_personal_memories_actor ON personal_memories(actor_id);

-- Work memories are a task record: append-only, same discipline as events.
CREATE OR REPLACE FUNCTION forbid_memory_mutation() RETURNS trigger AS $$
BEGIN RAISE EXCEPTION 'work_memories is append-only'; END; $$ LANGUAGE plpgsql;
CREATE TRIGGER trg_work_memories_append_only
  BEFORE UPDATE OR DELETE ON work_memories
  FOR EACH ROW EXECUTE FUNCTION forbid_memory_mutation();

GRANT SELECT ON work_memories, personal_memories TO mcp_ro;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO mcp_ro;

COMMIT;

-- artifact_ledger v1.1 — GPT design-review P0/P1 corrections (2026-12-23)
BEGIN;

-- Controlled vocabularies
CREATE TABLE IF NOT EXISTS projects (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text UNIQUE NOT NULL, note text);
INSERT INTO projects(name)
  SELECT DISTINCT project FROM artifacts WHERE project IS NOT NULL
ON CONFLICT (name) DO NOTHING;

CREATE TABLE IF NOT EXISTS hosts (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name text UNIQUE NOT NULL, note text);
INSERT INTO hosts(name) VALUES ('vm'),('lampy'),('laptop'),('github')
ON CONFLICT (name) DO NOTHING;

-- Actors: immutable key + active flag
ALTER TABLE actors ADD COLUMN IF NOT EXISTS actor_key text;
UPDATE actors SET actor_key = name WHERE actor_key IS NULL;
ALTER TABLE actors ALTER COLUMN actor_key SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS uq_actors_key ON actors(actor_key);
ALTER TABLE actors ADD COLUMN IF NOT EXISTS active boolean NOT NULL DEFAULT true;

-- Artifacts: project becomes a foreign key
ALTER TABLE artifacts ADD COLUMN IF NOT EXISTS project_id int REFERENCES projects(id);
UPDATE artifacts a SET project_id = p.id FROM projects p WHERE p.name = a.project;

-- Immutable versions (content identity lives here, not on the artifact)
CREATE TABLE IF NOT EXISTS artifact_versions (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  artifact_id bigint NOT NULL REFERENCES artifacts(id),
  version_number int NOT NULL,
  sha256 char(64), size_bytes bigint, media_type text,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (artifact_id, version_number));
INSERT INTO artifact_versions(artifact_id, version_number, sha256, size_bytes, media_type)
SELECT id, 1, sha256, size_bytes,
  CASE
    WHEN location LIKE '%.md' THEN 'text/markdown'
    WHEN location LIKE '%.py' THEN 'text/x-python'
    WHEN location LIKE '%.sh' THEN 'text/x-shellscript'
    WHEN location LIKE '%.jsonl' THEN 'application/x-ndjson'
    WHEN location LIKE '%.json' THEN 'application/json'
    WHEN location LIKE '%.csv' THEN 'text/csv'
    WHEN location LIKE '%.txt' THEN 'text/plain'
    WHEN location LIKE '%.pdf' THEN 'application/pdf'
    ELSE 'application/octet-stream' END
FROM artifacts
ON CONFLICT (artifact_id, version_number) DO NOTHING;
CREATE INDEX IF NOT EXISTS idx_versions_hash ON artifact_versions(sha256, size_bytes);

-- Physical locations (one version, many copies)
CREATE TABLE IF NOT EXISTS artifact_locations (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  version_id bigint NOT NULL REFERENCES artifact_versions(id),
  host_id int NOT NULL REFERENCES hosts(id),
  location text NOT NULL,
  canonical_location text NOT NULL,
  observed_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (host_id, canonical_location));
INSERT INTO artifact_locations(version_id, host_id, location, canonical_location)
SELECT v.id, h.id, a.location, a.location
FROM artifacts a
JOIN artifact_versions v ON v.artifact_id = a.id AND v.version_number = 1
JOIN hosts h ON h.name = a.host
ON CONFLICT (host_id, canonical_location) DO NOTHING;

-- Relationships (supersession and friends, explicit and recorded)
CREATE TABLE IF NOT EXISTS artifact_relationships (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  source_artifact_id bigint NOT NULL REFERENCES artifacts(id),
  target_artifact_id bigint NOT NULL REFERENCES artifacts(id),
  relationship_type text NOT NULL CHECK (relationship_type IN
    ('supersedes','duplicate_of','derived_from','references','implements')),
  created_by int REFERENCES actors(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  note text,
  CHECK (source_artifact_id <> target_artifact_id));

-- Import batch provenance
CREATE TABLE IF NOT EXISTS import_batches (
  id text PRIMARY KEY, note text, at timestamptz NOT NULL DEFAULT now());
INSERT INTO import_batches(id, note) VALUES
  ('IMPORT-20261223-001','Seed: ai-team tree + DeepSeek deliverables, from VM filesystem')
ON CONFLICT (id) DO NOTHING;

-- Events: reconstructable (before/after), correlated, version-linked
ALTER TABLE artifact_events ADD COLUMN IF NOT EXISTS version_id bigint
  REFERENCES artifact_versions(id);
ALTER TABLE artifact_events ADD COLUMN IF NOT EXISTS before_values jsonb;
ALTER TABLE artifact_events ADD COLUMN IF NOT EXISTS after_values jsonb;
ALTER TABLE artifact_events ADD COLUMN IF NOT EXISTS correlation_id text;
UPDATE artifact_events SET correlation_id = 'IMPORT-20261223-001'
  WHERE event = 'registered' AND correlation_id IS NULL;
UPDATE artifact_events e SET version_id = v.id
  FROM artifact_versions v
  WHERE v.artifact_id = e.artifact_id AND v.version_number = 1
    AND e.version_id IS NULL;
UPDATE artifact_events SET after_values =
  '{"basis":"GRADED-PASS grading file in the deliverable directory","method":"full grading from the downloaded manifest"}'::jsonb
  WHERE event = 'verified' AND after_values IS NULL;

-- artifact_date was set to the registration date for every seed row;
-- that manufactures a source date. Registered_at carries the truth.
UPDATE artifacts SET artifact_date = NULL WHERE artifact_date = DATE '2026-12-23';

-- Append-only enforcement on the events ledger
CREATE OR REPLACE FUNCTION forbid_event_mutation() RETURNS trigger AS $$
BEGIN RAISE EXCEPTION 'artifact_events is append-only'; END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_events_append_only ON artifact_events;
CREATE TRIGGER trg_events_append_only
  BEFORE UPDATE OR DELETE ON artifact_events
  FOR EACH ROW EXECUTE FUNCTION forbid_event_mutation();

-- Retire the v1 columns now living on versions/locations/projects
-- (drop the v1 views first: they depend on the columns being retired;
-- both are recreated below in their v1.1 form)
DROP VIEW IF EXISTS v_current_artifacts;
DROP VIEW IF EXISTS v_counts_by_project;
DROP INDEX IF EXISTS uq_artifacts_host_location;
ALTER TABLE artifacts DROP COLUMN IF EXISTS host;
ALTER TABLE artifacts DROP COLUMN IF EXISTS location;
ALTER TABLE artifacts DROP COLUMN IF EXISTS sha256;
ALTER TABLE artifacts DROP COLUMN IF EXISTS size_bytes;
ALTER TABLE artifacts DROP COLUMN IF EXISTS project;

-- Views: current artifacts with latest version + primary location
CREATE OR REPLACE VIEW v_current_artifacts AS
  SELECT a.id, a.slug, a.title, a.kind, a.status, a.summary,
         p.name AS project, act.name AS produced_by,
         v.version_number, v.sha256, v.size_bytes, v.media_type,
         h.name AS host, l.location, a.registered_at
  FROM artifacts a
  LEFT JOIN projects p ON p.id = a.project_id
  LEFT JOIN actors act ON act.id = a.produced_by
  JOIN LATERAL (SELECT * FROM artifact_versions vv
                WHERE vv.artifact_id = a.id
                ORDER BY vv.version_number DESC LIMIT 1) v ON true
  LEFT JOIN LATERAL (SELECT * FROM artifact_locations ll
                     WHERE ll.version_id = v.id LIMIT 1) l ON true
  LEFT JOIN hosts h ON h.id = l.host_id
  WHERE a.status NOT IN ('superseded','archived');

CREATE OR REPLACE VIEW v_counts_by_project AS
  SELECT p.name AS project, count(*) AS artifacts
  FROM artifacts a JOIN projects p ON p.id = a.project_id
  GROUP BY p.name ORDER BY artifacts DESC;

CREATE OR REPLACE VIEW v_counts_by_registrar AS
  SELECT a.name AS registrar, count(*) AS artifacts
  FROM artifacts ar JOIN actors a ON a.id = ar.registered_by
  GROUP BY a.name ORDER BY artifacts DESC;

CREATE OR REPLACE VIEW v_event_counts_by_actor AS
  SELECT a.name AS actor, e.event, count(*) AS events
  FROM artifact_events e JOIN actors a ON a.id = e.actor
  GROUP BY a.name, e.event ORDER BY events DESC;

GRANT SELECT ON projects, hosts, artifact_versions, artifact_locations,
  artifact_relationships, import_batches, v_counts_by_registrar,
  v_event_counts_by_actor TO mcp_ro;

COMMIT;

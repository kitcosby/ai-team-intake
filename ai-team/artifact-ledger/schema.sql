-- artifact_ledger v1 — Kit's team artifact ledger (2026-12-23)
CREATE TABLE IF NOT EXISTS actors (
  id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name  text UNIQUE NOT NULL,
  kind  text NOT NULL CHECK (kind IN ('human','ai','system')),
  note  text
);

CREATE TABLE IF NOT EXISTS artifacts (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  slug          text UNIQUE NOT NULL,
  title         text NOT NULL,
  kind          text NOT NULL CHECK (kind IN
                  ('document','script','manifest','report','dataset',
                   'record','code','data','other')),
  project       text,
  host          text NOT NULL CHECK (host IN ('vm','lampy','laptop','github')),
  location      text NOT NULL,
  sha256        char(64),
  size_bytes    bigint,
  status        text NOT NULL DEFAULT 'current' CHECK (status IN
                  ('draft','current','verified','shipped','superseded','archived')),
  summary       text,
  produced_by   int REFERENCES actors(id),
  supersedes_id bigint REFERENCES artifacts(id),
  artifact_date date,
  registered_at timestamptz NOT NULL DEFAULT now(),
  registered_by int REFERENCES actors(id),
  tags          text[] NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS artifact_events (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  artifact_id bigint NOT NULL REFERENCES artifacts(id),
  event       text NOT NULL CHECK (event IN
                ('registered','verified','corrected','superseded','moved','note')),
  actor       int REFERENCES actors(id),
  note        text,
  at          timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_artifacts_project  ON artifacts(project);
CREATE INDEX IF NOT EXISTS idx_artifacts_producer ON artifacts(produced_by);
CREATE INDEX IF NOT EXISTS idx_artifacts_status   ON artifacts(status);
CREATE INDEX IF NOT EXISTS idx_artifacts_tags     ON artifacts USING gin(tags);
CREATE INDEX IF NOT EXISTS idx_events_artifact    ON artifact_events(artifact_id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_artifacts_host_location
  ON artifacts(host, location);

CREATE OR REPLACE VIEW v_current_artifacts AS
  SELECT * FROM artifacts WHERE status NOT IN ('superseded','archived');

CREATE OR REPLACE VIEW v_counts_by_actor AS
  SELECT a.name AS actor, count(*) AS artifacts
  FROM artifacts ar JOIN actors a ON a.id = ar.produced_by
  GROUP BY a.name ORDER BY artifacts DESC;

CREATE OR REPLACE VIEW v_counts_by_project AS
  SELECT coalesce(project,'(none)') AS project, count(*) AS artifacts
  FROM artifacts GROUP BY project ORDER BY artifacts DESC;

INSERT INTO actors(name, kind, note) VALUES
  ('kit','human','Kit Cosby — owner, authority'),
  ('Muse','ai','Muse Cosby — team lead'),
  ('gpt','ai','GPT — design/review lane'),
  ('gemini','ai','Gemini — cross-check lane'),
  ('grok','ai','Grok — Build/programming lane'),
  ('deepseek','ai','DeepSeek — intake manifest lane'),
  ('gwen','ai','Gwen — Lampy administrator trainee'),
  ('system','system','Automated jobs and scripts')
ON CONFLICT (name) DO NOTHING;

GRANT SELECT ON actors, artifacts, artifact_events,
  v_current_artifacts, v_counts_by_actor, v_counts_by_project TO mcp_ro;

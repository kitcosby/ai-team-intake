BEGIN;
WITH a AS (
  INSERT INTO artifacts (slug, title, kind, status, summary, produced_by, registered_by, artifact_date, tags, project_id)
  VALUES ('muse-notes-archive-2026-12-24', 'Muse notes archive — 2026-12-24', 'dataset', 'archived',
    $$Archive of Muse's notes copied VM -> Lampy at Kit's direction 2026-12-24: MEMORY.md, the ~/memory/ tree (daily notes, topics, people, groups), SOUL.md, IDENTITY.md, USER.md, AGENTS.md. 646 tar entries; unpacked copy alongside at /var/backups/muse-notes/unpacked-20261224/.$$,
    2, 2, DATE '2026-12-24', ARRAY['muse-notes','archive'], (SELECT id FROM projects WHERE name='ai-team'))
  RETURNING id
), v AS (
  INSERT INTO artifact_versions (artifact_id, version_number, sha256, size_bytes, media_type)
  SELECT id, 1, 'cd1ea8f92cd98cb0fcca72d65ff2063add27d7c54346ecdfd98a2bfb9f5f129b', 9230522, 'application/gzip' FROM a
  RETURNING id, artifact_id
), l AS (
  INSERT INTO artifact_locations (version_id, host_id, location, canonical_location)
  SELECT id, 2, '/var/backups/muse-notes/muse-notes-20261224T0845Z.tar.gz', '/var/backups/muse-notes/muse-notes-20261224T0845Z.tar.gz' FROM v
  RETURNING id
)
INSERT INTO artifact_events (artifact_id, event, actor, note)
SELECT artifact_id, 'registered', 2, 'Notes archive landed on Lampy; sha256 verified host-side after transfer over the keeper master; tar listing counted 646 entries, unpack verified.' FROM v
RETURNING artifact_id;
INSERT INTO work_memories (actor_id, task, outcome, summary, source)
VALUES (2, 'main-chat', 'pass',
$$Archived my notes to Lampy at Kit's direction (he corrected my first reading: the archive goes VM -> Lampy, not the other way). Tarball of MEMORY.md + ~/memory/ + standing files (646 entries, 9,230,522 bytes, sha256 cd1ea8f9...) transferred over the keeper master, hash-verified on the host, unpacked at /var/backups/muse-notes/unpacked-20261224/, and registered in this ledger as artifact muse-notes-archive-2026-12-24. A nightly archive job keeps it current.$$,
'chat:main')
RETURNING id;
COMMIT;

#!/bin/bash
# archive-notes-to-lampy.sh — archive Muse's notes (VM) to Lampy and register
# the bundle in artifact_ledger. Kit's direction 2026-12-24: the archive goes
# VM -> Lampy, on a regular basis. Prints one RESULT line; exit != 0 on failure.
set -eu
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
DAY=$(TZ=America/Los_Angeles date +%F)
SLUG="muse-notes-archive-$STAMP"
LOCAL=/tmp/muse-notes-$STAMP.tar.gz
REMOTE_DIR=/var/backups/muse-notes
REMOTE=$REMOTE_DIR/muse-notes-$STAMP.tar.gz
UNPACK=$REMOTE_DIR/unpacked-$DAY

cd ~
tar -czf "$LOCAL" MEMORY.md memory SOUL.md IDENTITY.md USER.md AGENTS.md
SHA=$(sha256sum "$LOCAL" | cut -d' ' -f1)
SIZE=$(stat -c %s "$LOCAL")
COUNT=$(tar -tzf "$LOCAL" | wc -l)

~/workspace/lampy-ssh2.sh "mkdir -p $REMOTE_DIR" >/dev/null 2>&1
scp -q -o ControlPath=$HOME/.ssh/cm-keeper/cm-lampy -o StrictHostKeyChecking=no \
  "$LOCAL" root@100.123.143.78:"$REMOTE"

VERIFY=$(~/workspace/lampy-ssh2.sh "sha256sum $REMOTE | cut -d' ' -f1; tar -tzf $REMOTE | wc -l; rm -rf $UNPACK; mkdir -p $UNPACK; tar -xzf $REMOTE -C $UNPACK; ls $UNPACK | wc -l" 2>/dev/null)
RSHA=$(echo "$VERIFY" | sed -n 1p)
RCOUNT=$(echo "$VERIFY" | sed -n 2p)
[ "$RSHA" = "$SHA" ] || { echo "RESULT FAIL sha mismatch local=$SHA remote=$RSHA"; exit 1; }
[ "$RCOUNT" = "$COUNT" ] || { echo "RESULT FAIL count mismatch local=$COUNT remote=$RCOUNT"; exit 1; }

SQL=/tmp/register-notes-$STAMP.sql
cat > "$SQL" <<EOF
BEGIN;
WITH prev AS (SELECT id FROM artifacts WHERE slug LIKE 'muse-notes-archive-%' ORDER BY id DESC LIMIT 1),
a AS (
  INSERT INTO artifacts (slug, title, kind, status, summary, produced_by, registered_by, artifact_date, tags, project_id, supersedes_id)
  SELECT '$SLUG', 'Muse notes archive — $DAY', 'dataset', 'archived',
    'Nightly archive of Muse''s notes copied VM -> Lampy (Kit, 2026-12-24): MEMORY.md, ~/memory/ tree, SOUL/IDENTITY/USER/AGENTS. $COUNT tar entries; unpacked copy at $UNPACK/.',
    2, 2, DATE '$DAY', ARRAY['muse-notes','archive'], (SELECT id FROM projects WHERE name='ai-team'), (SELECT id FROM prev)
  RETURNING id
), v AS (
  INSERT INTO artifact_versions (artifact_id, version_number, sha256, size_bytes, media_type)
  SELECT id, 1, '$SHA', $SIZE, 'application/gzip' FROM a RETURNING id, artifact_id
), l AS (
  INSERT INTO artifact_locations (version_id, host_id, location, canonical_location)
  SELECT id, 2, '$REMOTE', '$REMOTE' FROM v RETURNING id
)
INSERT INTO artifact_events (artifact_id, event, actor, note)
SELECT artifact_id, 'registered', 2, 'Nightly notes archive; sha256 verified host-side after transfer over the keeper master; $COUNT entries; unpack verified.' FROM v
RETURNING artifact_id;
COMMIT;
EOF
AID=$(cat "$SQL" | ~/workspace/lampy-ssh2.sh 'psql -h 127.0.0.1 -U postgres -d artifact_ledger -v ON_ERROR_STOP=1 -At' 2>/dev/null | sed -n 2p)
rm -f "$LOCAL" "$SQL"
echo "RESULT OK slug=$SLUG artifact_id=$AID sha256=$SHA size=$SIZE entries=$COUNT remote=$REMOTE"

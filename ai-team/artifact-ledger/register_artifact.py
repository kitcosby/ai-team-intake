#!/usr/bin/env python3
"""register_artifact.py — register one artifact in the Lampy artifact_ledger.

Written by Muse (team lead) 2026-12-23 after Grok's Build hit its
free-tier limit; built to the spec Muse issued to Grok, updated for
the v1.1 schema (GPT design review): identity on artifacts, content on
artifact_versions, copies on artifact_locations, history in
artifact_events (append-only), links in artifact_relationships.

Usage:
  register_artifact.py --slug SLUG --title TITLE --kind KIND \
      --project PROJECT --host HOST --path PATH \
      --producer NAME --registrar NAME \
      [--status STATUS] [--summary TEXT] [--tags a,b,c] \
      [--supersedes SLUG] [--dry-run]

Connection: DSN from env ARTIFACT_LEDGER_DSN (psycopg3). No hardcoded
credentials. The file's sha256 and size are always computed here,
never taken from the caller.

Exit codes: 0 success, 1 usage/validation error, 2 database error.
"""
import argparse, hashlib, os, sys

MEDIA_TYPES = {
    '.md': 'text/markdown', '.txt': 'text/plain', '.py': 'text/x-python',
    '.sh': 'text/x-shellscript', '.sql': 'text/x-sql',
    '.json': 'application/json', '.jsonl': 'application/x-ndjson',
    '.csv': 'text/csv', '.pdf': 'application/pdf',
}

def fail(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)

def main():
    ap = argparse.ArgumentParser(description="Register an artifact in artifact_ledger")
    ap.add_argument('--slug', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--kind', required=True)
    ap.add_argument('--project', required=True)
    ap.add_argument('--host', required=True)
    ap.add_argument('--path', required=True)
    ap.add_argument('--producer', required=True)
    ap.add_argument('--registrar', required=True)
    ap.add_argument('--status', default='current')
    ap.add_argument('--summary', default=None)
    ap.add_argument('--tags', default='')
    ap.add_argument('--supersedes', default=None)
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    if not os.path.isfile(args.path):
        fail(f"path is not a file: {args.path}")
    h = hashlib.sha256()
    size = 0
    with open(args.path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
            size += len(chunk)
    sha = h.hexdigest()
    media = MEDIA_TYPES.get(os.path.splitext(args.path)[1].lower(),
                            'application/octet-stream')
    tags = [t.strip() for t in args.tags.split(',') if t.strip()]

    if args.dry_run:
        print(f"DRY RUN — would register slug={args.slug} kind={args.kind} "
              f"project={args.project} host={args.host} path={args.path} "
              f"sha256={sha} size={size} media={media} status={args.status} "
              f"producer={args.producer} registrar={args.registrar} "
              f"tags={tags} supersedes={args.supersedes}")
        return 0

    dsn = os.environ.get('ARTIFACT_LEDGER_DSN')
    if not dsn:
        fail("ARTIFACT_LEDGER_DSN is not set", 2)
    try:
        import psycopg
    except ImportError:
        fail("psycopg (v3) is not installed on this host", 2)

    try:
        with psycopg.connect(dsn) as conn:
            with conn.cursor() as cur:
                def lookup(table, name):
                    cur.execute(f"SELECT id FROM {table} WHERE name = %s", (name,))
                    row = cur.fetchone()
                    if row is None:
                        fail(f"unknown {table[:-1]}: {name!r} (no silent creation)")
                    return row[0]

                project_id = lookup('projects', args.project)
                host_id = lookup('hosts', args.host)
                cur.execute("SELECT id FROM actors WHERE name = %s", (args.producer,))
                row = cur.fetchone()
                if row is None:
                    fail(f"unknown actor (producer): {args.producer!r}")
                producer_id = row[0]
                cur.execute("SELECT id FROM actors WHERE name = %s", (args.registrar,))
                row = cur.fetchone()
                if row is None:
                    fail(f"unknown actor (registrar): {args.registrar!r}")
                registrar_id = row[0]

                cur.execute("SELECT id FROM artifacts WHERE slug = %s", (args.slug,))
                if cur.fetchone() is not None:
                    fail(f"slug already exists: {args.slug} (no upsert; "
                         "register a new version or use a new slug)")

                old_id = None
                if args.supersedes:
                    cur.execute("SELECT id FROM artifacts WHERE slug = %s",
                                (args.supersedes,))
                    row = cur.fetchone()
                    if row is None:
                        fail(f"supersedes target not found: {args.supersedes}")
                    old_id = row[0]

                cur.execute(
                    "INSERT INTO artifacts(slug,title,kind,project_id,status,"
                    "summary,produced_by,registered_by,tags) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
                    (args.slug, args.title, args.kind, project_id, args.status,
                     args.summary, producer_id, registrar_id, tags))
                artifact_id = cur.fetchone()[0]

                cur.execute(
                    "INSERT INTO artifact_versions(artifact_id,version_number,"
                    "sha256,size_bytes,media_type) VALUES (%s,1,%s,%s,%s) "
                    "RETURNING id", (artifact_id, sha, size, media))
                version_id = cur.fetchone()[0]

                cur.execute(
                    "INSERT INTO artifact_locations(version_id,host_id,location,"
                    "canonical_location) VALUES (%s,%s,%s,%s)",
                    (version_id, host_id, args.path, args.path))

                cur.execute(
                    "INSERT INTO artifact_events(artifact_id,event,actor,note,"
                    "version_id) VALUES (%s,'registered',%s,%s,%s)",
                    (artifact_id, registrar_id,
                     f"Registered via register_artifact.py (host={args.host})",
                     version_id))

                if old_id is not None:
                    cur.execute(
                        "INSERT INTO artifact_relationships(source_artifact_id,"
                        "target_artifact_id,relationship_type,created_by,note) "
                        "VALUES (%s,%s,'supersedes',%s,%s)",
                        (artifact_id, old_id, registrar_id,
                         "Registered with --supersedes"))
                    cur.execute(
                        "UPDATE artifacts SET status='superseded' WHERE id=%s",
                        (old_id,))
                    cur.execute(
                        "INSERT INTO artifact_events(artifact_id,event,actor,"
                        "note,version_id) VALUES (%s,'superseded',%s,%s,%s)",
                        (old_id, registrar_id,
                         f"Superseded by {args.slug}", version_id))
                    cur.execute(
                        "INSERT INTO artifact_events(artifact_id,event,actor,"
                        "note,version_id) VALUES (%s,'note',%s,%s,%s)",
                        (artifact_id, registrar_id,
                         f"Supersedes {args.supersedes}", version_id))
            conn.commit()
    except SystemExit:
        raise
    except Exception as e:
        print(f"error: database failure: {e}", file=sys.stderr)
        return 2

    print(f"registered {args.slug} (id={artifact_id}, sha256={sha[:12]}…, "
          f"size={size})")
    return 0

if __name__ == '__main__':
    sys.exit(main())

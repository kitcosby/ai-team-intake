#!/usr/bin/env python3
"""Seed the artifact_ledger from the VM filesystem (2026-12-23).
Walks ~/workspace/ai-team/** and ~/workspace/deepseek/deliverables/**,
computes real sha256/size, attributes producer from the record, and
emits SQL on stdout for piping into psql on Lampy."""
import hashlib, os, sys

HOME = os.path.expanduser('~')
ROOTS = [
    (os.path.join(HOME, 'workspace/ai-team'), 'ai-team'),
    (os.path.join(HOME, 'workspace/deepseek/deliverables'), 'deepseek'),
]
SKIP_DIRS = {'__pycache__'}
SKIP_EXT = {'.pyc'}

def q(s):
    if s is None:
        return 'NULL'
    return "'" + str(s).replace("'", "''") + "'"

def kind_of(path):
    ext = os.path.splitext(path)[1].lower()
    name = os.path.basename(path)
    if name == 'manifest.jsonl' or name.startswith('manifest'):
        return 'manifest'
    if ext == '.py' or ext == '.sh':
        return 'script'
    if ext in ('.jsonl', '.json', '.csv'):
        return 'dataset'
    if ext in ('.md', '.txt', '.pdf'):
        return 'document'
    return 'other'

def producer_of(rel):
    if rel.startswith('deepseek/'):
        return 'deepseek'
    if '/gpt-' in rel or rel.startswith('ai-team/gpt-'):
        return 'gpt'
    if '/gemini-' in rel or rel.startswith('ai-team/gemini-'):
        return 'gemini'
    if '/grok-' in rel or rel.startswith('ai-team/grok-'):
        return 'grok'
    return 'Muse'

def project_of(rel):
    if rel.startswith('deepseek/'):
        return 'r-theory'
    if 'bible' in rel:
        return 'bible'
    if 'rb01' in rel or 'mail-pipeline' in rel:
        return 'lampy'
    return 'ai-team'

rows = []
for base, tag in ROOTS:
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1].lower() in SKIP_EXT:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, os.path.join(HOME, 'workspace'))
            h = hashlib.sha256()
            size = 0
            with open(full, 'rb') as f:
                for chunk in iter(lambda: f.read(1 << 20), b''):
                    h.update(chunk)
                    size += len(chunk)
            slug = rel.lower().replace('_', '-').replace(' ', '-')
            status = 'current'
            note = None
            if fn == 'manifest.jsonl' and tag == 'deepseek':
                gpath = os.path.join(dirpath, 'grading.md')
                graded_pass = False
                if os.path.exists(gpath):
                    with open(gpath, errors='replace') as g:
                        if 'GRADED-PASS' in g.read():
                            graded_pass = True
                if graded_pass:
                    status = 'verified'
                    note = 'GRADED-PASS by Muse; see grading.md in same directory'
            rows.append((slug, fn, kind_of(full), project_of(rel), 'vm',
                         full, h.hexdigest(), size, status,
                         producer_of(rel), note))

print('BEGIN;')
print("SET LOCAL client_min_messages = warning;")
for slug, title, kind, project, host, loc, sha, size, status, producer, note in rows:
    print(
        "INSERT INTO artifacts(slug,title,kind,project,host,location,sha256,"
        "size_bytes,status,produced_by,registered_by,artifact_date) VALUES ("
        f"{q(slug)},{q(title)},{q(kind)},{q(project)},{q(host)},{q(loc)},"
        f"{q(sha)},{size},{q(status)},"
        f"(SELECT id FROM actors WHERE name={q(producer)}),"
        f"(SELECT id FROM actors WHERE name='Muse'),'2026-12-23') "
        "ON CONFLICT (slug) DO NOTHING RETURNING id;"
    )
    # registered event (only meaningful when the insert landed; guarded by slug lookup)
    print(
        "INSERT INTO artifact_events(artifact_id,event,actor,note) "
        f"SELECT id,'registered',(SELECT id FROM actors WHERE name='Muse'),"
        f"{q('Seed registration 2026-12-23 from VM filesystem')} "
        f"FROM artifacts WHERE slug={q(slug)} "
        "AND NOT EXISTS (SELECT 1 FROM artifact_events e WHERE e.artifact_id=artifacts.id AND e.event='registered');"
    )
    if status == 'verified':
        print(
            "INSERT INTO artifact_events(artifact_id,event,actor,note) "
            f"SELECT id,'verified',(SELECT id FROM actors WHERE name='Muse'),"
            f"{q(note)} FROM artifacts WHERE slug={q(slug)} "
            "AND NOT EXISTS (SELECT 1 FROM artifact_events e WHERE e.artifact_id=artifacts.id AND e.event='verified');"
        )
print('COMMIT;')
print(f"-- seed rows emitted: {len(rows)}", file=sys.stderr)

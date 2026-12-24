#!/usr/bin/env python3
"""verify_ledger.py — re-hash files against the artifact_ledger.

Written by Muse (team lead) 2026-12-23, to the spec Muse issued to
Grok's Build (which hit its free-tier limit). Read-only: never writes
to the database or the filesystem.

Input: a ledger export as JSON (one object per artifact location):
  [{"slug": ..., "host": ..., "location": ..., "sha256": ...,
    "size_bytes": ...}, ...]
Produce it with:
  psql -d artifact_ledger -t -A -c "SELECT json_agg(...) ..."  (see
  the weekly verification job) — or any equivalent export.

Usage:
  verify_ledger.py --export EXPORT.json --as-host vm [--limit N]

Only rows whose host equals --as-host are checked (a machine can only
re-hash its own files); other rows are counted as SKIPPED-HOST.
Prints one line per checked artifact: OK / MISSING / HASH-MISMATCH /
SIZE-MISMATCH with slug, then a summary line counted from the checks
actually performed.

Exit codes: 0 all checked OK, 1 any mismatch/missing, 2 usage/IO error.
"""
import argparse, hashlib, json, os, sys

def main():
    ap = argparse.ArgumentParser(description="Verify ledger hashes against files")
    ap.add_argument('--export', required=True)
    ap.add_argument('--as-host', required=True)
    ap.add_argument('--limit', type=int, default=None)
    args = ap.parse_args()

    try:
        rows = json.load(open(args.export))
    except Exception as e:
        print(f"error: cannot read export: {e}", file=sys.stderr)
        return 2

    counts = {'OK': 0, 'MISSING': 0, 'HASH-MISMATCH': 0,
              'SIZE-MISMATCH': 0, 'SKIPPED-HOST': 0}
    checked = 0
    for row in rows:
        if row.get('host') != args.as_host:
            counts['SKIPPED-HOST'] += 1
            continue
        if args.limit is not None and checked >= args.limit:
            break
        checked += 1
        slug, path = row['slug'], row['location']
        if not os.path.isfile(path):
            counts['MISSING'] += 1
            print(f"MISSING {slug} {path}")
            continue
        h = hashlib.sha256()
        size = 0
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
                size += len(chunk)
        if size != row['size_bytes']:
            counts['SIZE-MISMATCH'] += 1
            print(f"SIZE-MISMATCH {slug} ledger={row['size_bytes']} disk={size}")
        elif h.hexdigest() != row['sha256']:
            counts['HASH-MISMATCH'] += 1
            print(f"HASH-MISMATCH {slug}")
        else:
            counts['OK'] += 1
            print(f"OK {slug}")
    print("SUMMARY " + " ".join(f"{k}={v}" for k, v in counts.items()))
    bad = counts['MISSING'] + counts['HASH-MISMATCH'] + counts['SIZE-MISMATCH']
    return 0 if bad == 0 else 1

if __name__ == '__main__':
    sys.exit(main())

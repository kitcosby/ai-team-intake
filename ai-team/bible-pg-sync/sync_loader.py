#!/usr/bin/env python3
"""Bible PG sync loader — refresh shared corpus tables in a cloned PG
database from the authoritative SQLite corpus (bible_v2.db).

Usage: sync_loader.py <target_db> <sqlite_path>
Run as the postgres OS user on Lampy (peer auth, socket /tmp).

- Tables present in BOTH SQLite and the PG target: TRUNCATE + reload.
- Tables only in SQLite: CREATE (type-mapped, no constraints) + load,
  then mirror the SELECT grants of an existing corpus table.
- Tables only in PG (embedding stores, PG-native verse tables, *_bak_*):
  never touched.
- Views in SQLite (type='view') are skipped.
Values are converted per the PG column type (boolean/integer/float).
"""
import sqlite3, sys, json
import psycopg

target_db, sqlite_path = sys.argv[1], sys.argv[2]
only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None

sq = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
sq_tables = {r[0] for r in sq.execute(
    "SELECT name FROM sqlite_master WHERE type='table' "
    "AND name NOT LIKE 'sqlite_%'")}

pg = psycopg.connect(host="/tmp", user="postgres", dbname=target_db,
                     autocommit=True)
pg_tables = {}
for t, c, ty in pg.execute(
        "SELECT table_name, column_name, data_type "
        "FROM information_schema.columns WHERE table_schema='public' "
        "ORDER BY table_name, ordinal_position"):
    pg_tables.setdefault(t, []).append((c, ty))

TYPEMAP = {"INTEGER": "bigint", "INT": "bigint", "TEXT": "text",
           "REAL": "double precision", "DOUBLE": "double precision",
           "BLOB": "bytea", "NUMERIC": "numeric", "BOOLEAN": "boolean"}

def convert(v, pgtype):
    if v is None:
        return None
    if pgtype == "boolean":
        return v in (1, "1", "true", "t", True)
    if pgtype in ("integer", "smallint", "bigint"):
        return int(v)
    if pgtype in ("real", "double precision", "numeric"):
        return float(v)
    if pgtype == "bytea" and isinstance(v, str):
        return v.encode()
    return v

report = {}
shared = sorted(sq_tables & set(pg_tables))
sqlite_only = sorted(sq_tables - set(pg_tables))
if only is not None:
    shared = [t for t in shared if t in only]
    sqlite_only = []

if shared:
    pg.execute("TRUNCATE TABLE " +
               ", ".join(f'"{t}"' for t in shared))

def load_shared(t):
    cols = pg_tables[t]
    colnames = [c for c, _ in cols]
    sel = f'SELECT {",".join(chr(34)+c+chr(34) for c in colnames)} FROM "{t}"'
    n = 0
    with pg.cursor() as cur:
        with cur.copy(f'COPY "{t}" ({",".join(colnames)}) FROM STDIN') as cp:
            for row in sq.execute(sel):
                cp.write_row([convert(v, ty) for v, (_, ty) in zip(row, cols)])
                n += 1
    return n

# FK-respecting load order is unknown a priori (PG enforces FKs the
# SQLite source does not), so load in passes: a table whose parents are
# not yet loaded fails its COPY atomically and is retried next pass.
remaining = list(shared)
for attempt in range(8):
    failed = []
    for t in remaining:
        try:
            report[t] = load_shared(t)
            print(f"shared {t}: {report[t]}", flush=True)
        except Exception as e:
            failed.append(t)
            print(f"defer  {t}: {type(e).__name__}", flush=True)
    if not failed:
        break
    if len(failed) == len(remaining):
        raise RuntimeError(f"no progress; stuck on {failed}")
    remaining = failed

for t in sqlite_only:
    info = sq.execute(f'PRAGMA table_info("{t}")').fetchall()
    defs = []
    for _, name, typ, *_ in info:
        base = (typ or "TEXT").split("(")[0].strip().upper()
        defs.append(f'"{name}" {TYPEMAP.get(base, "text")}')
    pg.execute(f'DROP TABLE IF EXISTS "{t}"')
    pg.execute(f'CREATE TABLE "{t}" ({", ".join(defs)})')
    colnames = [r[1] for r in info]
    pgtypes = [(c, TYPEMAP.get((ty or "TEXT").split("(")[0].strip().upper(), "text"))
               for _, c, ty, *_ in [(r[0], r[1], r[2]) for r in info]]
    sel = f'SELECT {",".join(chr(34)+c+chr(34) for c in colnames)} FROM "{t}"'
    n = 0
    with pg.cursor() as cur:
        with cur.copy(f'COPY "{t}" ({",".join(colnames)}) FROM STDIN') as cp:
            for row in sq.execute(sel):
                cp.write_row([convert(v, ty) for v, (_, ty) in zip(row, pgtypes)])
                n += 1
    # mirror grants from an existing corpus table
    pg.execute(f'GRANT SELECT ON "{t}" TO mcp_ro')
    report[t] = n
    print(f"new    {t}: {n}", flush=True)

pg.execute("ANALYZE")
print(json.dumps({"target": target_db, "loaded": report,
                  "pg_only_untouched": sorted(set(pg_tables) - sq_tables)}))

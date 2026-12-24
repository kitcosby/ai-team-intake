#!/usr/bin/env python3
"""Target-side verification battery for the Bible PG sync.
Usage: verify_battery.py <pg_db> <sqlite_path>
Compares the PG target against the authoritative SQLite source and
prints one PASS/FAIL line per check plus a summary JSON."""
import sqlite3, sys, json
import psycopg

db, sqlite_path = sys.argv[1], sys.argv[2]
sq = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
pg = psycopg.connect(host="/tmp", user="postgres", dbname=db, autocommit=True)

fails = []
def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}", flush=True)
    if not ok:
        fails.append(name)

# 1. per-table counts, all tables loaded from SQLite
sq_tables = [r[0] for r in sq.execute(
    "SELECT name FROM sqlite_master WHERE type='table' "
    "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
mismatch = []
for t in sq_tables:
    s = sq.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    try:
        p = pg.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    except Exception as e:
        mismatch.append((t, s, f"ERR {e}")); continue
    if s != p:
        mismatch.append((t, s, p))
check("per-table counts (all SQLite tables)", not mismatch,
      f"{len(sq_tables)} tables; mismatches: {mismatch[:6]}")

# 2. books / verses headline
b = pg.execute("SELECT COUNT(*) FROM books").fetchone()[0]
check("books == 89", b == 89, f"books={b}")
v, mn, mx, dv = pg.execute(
    "SELECT COUNT(*), MIN(verse_id), MAX(verse_id), "
    "COUNT(DISTINCT verse_id) FROM verses").fetchone()
check("verses == 42086 contiguous 1..42086",
      (v, mn, mx, dv) == (42086, 1, 42086, 42086),
      f"count={v} min={mn} max={mx} distinct={dv}")

# 3. per-book verse counts vs source
src = dict(sq.execute("SELECT book_id, COUNT(*) FROM verses GROUP BY 1"))
tgt = dict(pg.execute("SELECT book_id, COUNT(*) FROM verses GROUP BY 1"))
check("per-book verse counts match source (89 books)", src == tgt,
      f"source books={len(src)} target books={len(tgt)}")

# 4. FK gate: kjv_words.strongs violations
q = ("SELECT COUNT(*) FROM kjv_words WHERE strongs IS NOT NULL "
     "AND strongs <> '' AND strongs NOT IN (SELECT strongs FROM strongs)")
sv = sq.execute(q).fetchone()[0]
tv = pg.execute(q).fetchone()[0]
check("kjv_words.strongs violations: no new over source",
      tv == sv == 176042, f"source={sv} target={tv} gate=176042")

# 5. orphan checks, source vs target
orphans = {
  "word_alignment.verse_id": (
    "SELECT COUNT(*) FROM word_alignment w LEFT JOIN verses v "
    "ON v.verse_id = w.verse_id WHERE v.verse_id IS NULL"),
  "word_alignment.kjv_word_id": (
    "SELECT COUNT(*) FROM word_alignment w LEFT JOIN kjv_words k "
    "ON k.kjv_word_id = w.kjv_word_id WHERE w.kjv_word_id IS NOT NULL "
    "AND k.kjv_word_id IS NULL"),
  "kjv_words.verse_id": (
    "SELECT COUNT(*) FROM kjv_words k LEFT JOIN verses v "
    "ON v.verse_id = k.verse_id WHERE v.verse_id IS NULL"),
  "glosses.strongs": (
    "SELECT COUNT(*) FROM glosses g LEFT JOIN strongs s "
    "ON s.strongs = g.strongs WHERE s.strongs IS NULL"),
}
for name, q in orphans.items():
    s = sq.execute(q).fetchone()[0]
    t = pg.execute(q).fetchone()[0]
    check(f"orphans {name}: target <= source", t <= s,
          f"source={s} target={t}")

# 6. spot checks: word-level KJV text of sample verses, incl. new books
samples = [(1, 1, 1), (67, 1, 1), (79, 1, 1), (91, 1, 1), (97, 1, 1),
           (79, 7, 1)]
bad = []
for book, ch, vs in samples:
    vid = sq.execute("SELECT verse_id FROM verses WHERE book_id=? "
                     "AND chapter=? AND verse=?", (book, ch, vs)).fetchone()
    if not vid:
        bad.append((book, ch, vs, "no source verse")); continue
    q = ("SELECT kjv_word FROM kjv_words WHERE verse_id={} "
         "ORDER BY kjv_pos")
    s = " ".join(r[0] for r in sq.execute(q.format(vid[0])))
    t = " ".join(r[0] for r in pg.execute(q.format(vid[0])))
    if s != t or not s:
        bad.append((book, ch, vs, "word sequence differs or empty"))
check("spot-check KJV word sequences (Gen/Tobit/4Ezra/Enoch/AscIsa)",
      not bad, f"samples={len(samples)} bad={bad}")
# books 93 and 101 have no kjv_words in the SOURCE (word-level layer not
# built for them); the target must reproduce that emptiness exactly.
for bk in (93, 101):
    s = sq.execute("SELECT COUNT(*) FROM kjv_words k JOIN verses v "
                   "ON v.verse_id=k.verse_id WHERE v.book_id=?",
                   (bk,)).fetchone()[0]
    t = pg.execute("SELECT COUNT(*) FROM kjv_words k JOIN verses v "
                   "ON v.verse_id=k.verse_id WHERE v.book_id=%s",
                   (bk,)).fetchone()[0]
    check(f"book {bk} kjv_words emptiness matches source", s == t == 0,
          f"source={s} target={t}")

# 7. grants for the gateway read role on new tables
gr = pg.execute(
    "SELECT table_name, grantee, privilege_type FROM "
    "information_schema.role_table_grants WHERE grantee='mcp_ro' "
    "AND table_name IN ('lxx_alignment','meqabyan_gloss','meqabyan_words')"
).fetchall()
check("mcp_ro SELECT grants on new tables", len(gr) >= 3, f"grants={gr}")

print(json.dumps({"db": db, "failures": fails}))
sys.exit(1 if fails else 0)

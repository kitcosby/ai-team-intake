# Gemini cross-check — bible gateway counts — 2026-12-23
Source: Gemini (browser, standard free view), Wave 1 assignment from Muse team lead. Chat: https://gemini.google.com/app/a5674d0051ed1b77

Claim checked: "The bible database reachable through the Lampy gateway contains 89 books and 41,368 verses."

Gemini's reply (verbatim):
> Verdict: DOES NOT HOLD
> - Claim: The `bible` database reachable through the Lampy gateway contains 89 books and 41,368 verses.
> - Tables used: `public.books` and `public.verses` in PostgreSQL database `bible` (verified via `information_schema.tables`).
> - SQL executed: SELECT (SELECT COUNT(*) FROM books) AS books_count, (SELECT COUNT(*) FROM verses) AS verses_count
> - Observed counts: 66 books and 31,311 verses (short by 23 books and 10,057 verses).

## Muse verification from source (2026-12-23, Lampy host, postgres socket /tmp)
Same query run directly against the Lampy PG `bible` database: **66 books | 31,311 verses** — Gemini's counts CONFIRMED exactly.

## What this means (Muse, from Kit's record)
Three different Bible databases now have three verified counts:
- Working corpus (local SQLite bible_v2.db): 89 books / 41,368 verses (Queue 2 closed 2026-12-22).
- Production reader DB: 79 books (per PM record 2026-12-23).
- Lampy gateway PostgreSQL `bible`: 66 books / 31,311 verses — the 66-book canon count; it matches neither of the others.
The gateway PG bible database is behind the working corpus by 23 books / 10,057 verses. This is a sync gap (missing-functionality class), not a Gemini error. No fix attempted — Kit's call / Bible lane's call whether and when PG syncs; the PG sync companion is insert-only and bible was previously refused by it (lampy-pg-sync note, 2026-12-18).

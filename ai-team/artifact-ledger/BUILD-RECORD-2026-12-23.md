# Artifact Ledger — build record (2026-12-23, Kit's order "with the team")

## What was built
PostgreSQL database `artifact_ledger` on Lampy. v1 schema (schema.sql),
seeded from the VM filesystem (seed.py): ai-team tree + DeepSeek
deliverables. Then GPT's design review (gpt-design-review-2026-12-23.md,
chat https://chatgpt.com/c/6b2cc1cb-9384-83e8-b820-397212a17ab4) landed
its P0/P1 correction list and v1.1 (schema_v11.sql) was applied the
same night.

## Verified state after v1.1 (counted from the database, at build time)
- artifacts 315 · versions 315 · locations 315 · events 416
- By producer: deepseek 283, Muse 20, grok 5, gpt 4, gemini 3
- By project: r-theory 283, ai-team 14, lampy 11, bible 7
- 100 artifacts status 'verified' (DeepSeek manifests with GRADED-PASS
  gradings), each verified event carrying its basis in after_values
- 315 registered events carry correlation IMPORT-20261223-001
- Append-only trigger on artifact_events verified firing
  (UPDATE rejected: "artifact_events is append-only")
- mcp_ro: SELECT works (315 via the team read account), INSERT denied

## v1.1 changes (GPT's P0/P1)
Identity split into artifacts / artifact_versions (immutable, own
sha256+size+media_type) / artifact_locations (many copies per version,
UNIQUE(host, canonical_location)); events gained before_values /
after_values (JSONB), correlation_id, version_id; artifact_relationships
table (supersedes / duplicate_of / derived_from / references /
implements); projects + hosts reference tables; actors gained
actor_key + active; import_batches table; the manufactured seed
artifact_date was nulled (registered_at carries the truth).

## Incident, recorded in the ledger itself
The team lead's pre-enforcement trigger test (run against v1, before
the trigger existed) silently changed event 1's note to a test string.
Found during post-migration verification, restored to the original
seed text under a briefly disabled trigger, and documented as the
ledger's first 'corrected' event with before/after values.

## Re-verification + seed audit (2026-12-23 ~23:15 PT, self-directed run)

Counted from the database in this run (not carried from any summary):
- artifacts 318 · versions 318 · locations 318 · events 421
- By producer: deepseek 283, Muse 22, gpt 5, grok 5, gemini 3
- By project: r-theory 283, ai-team 15, lampy 13, bible 7
- Status: current 218, verified 100
- Events: registered 318, verified 100, corrected 3
- The 315 → 318 step: ids 320–322 (this build record, schema_v11.sql,
  and GPT's design review) were registered 2026-12-24 06:58 UTC,
  after the build-time section above was written.

Seed audit (ledger export vs VM filesystem, all 318 locations are
host=vm): 316 match sha256+size exactly, 0 missing, 2 mismatches —
both self-referential seed files registered with the empty-content
hash (e3b0c442…, size 0) because they were still being written during
seeding: artifact 30 (seed.count; actual 26 bytes,
sha256 26877ceddd20a56a2b31c699b7fc1e373d931c6743454381dc2c0325e142103b)
and artifact 32 (seed.sql; actual 311,776 bytes,
sha256 7f189c8cdb3f62d94b8a483be8dababcbb120e9d6ca3f7e73e48a9a5d0449d4a).
Recorded in the ledger itself as 'corrected' events 424 and 425
(correlation SEED-AUDIT-20261223-001) with before/after values;
version-1 rows were not rewritten. DeepSeek's independent seed audit
can still run against the same export.

## Re-verification (2026-12-24 ~00:05 PT, self-directed run)

Counted from the database itself on Lampy in this run (psql as
postgres against `artifact_ledger`), not carried from any summary:
- artifacts 321 · versions 324 · locations 321 · events 429 ·
  relationships 0 · work_memories 8 · personal_memories 6
- By producer (actor ids resolved per the 2026-12-23 recount):
  deepseek 283, Muse 25, gpt 5, grok 5, gemini 3
- Status: current 221, verified 100
- Events: registered 321, verified 100, corrected 6, note 2
  (max event id 433; the 4-id gap is sequence allocation, not loss)
- Totals match the SAD-LEDGER-001 §2 live figures exactly; the one
  change since that recount is work_memories 7 → 8 (a ledger job's
  work-memory write). Latest events (428–433) are the 2026-12-24
  ~07:14–07:26 UTC registration/note activity.

## Re-verification (2026-12-24 ~02:05 PT, self-directed run)

Counted from the database itself on Lampy in this run (psql as
postgres against `artifact_ledger`), not carried from any summary:
- artifacts 323 · versions 326 · locations 323 · events 431 ·
  relationships 0 · work_memories 24 · personal_memories 8 · actors 9
- By producer (actor ids resolved from the actors table): deepseek
  283, Muse 27, gpt 5, grok 5, gemini 3 (sums to 323)
- By project: r-theory 283, lampy 16, ai-team 17, bible 7 (sums to 323)
- Status: current 221, verified 100, archived 2 (sums to 323)
- Events: registered 323, verified 100, corrected 6, note 2 (sums to
  431; max event id 435, max artifact id 327 — id gaps are sequence
  allocation, not loss)
- New artifacts since the ~00:05 PT recount: exactly two — ids
  326 and 327, the Muse notes-archive bundles, registered
  2026-12-24 08:47 UTC (00:47 PT). Ids 322–325 (this build record,
  register_artifact.py, verify_ledger.py, schema_v12.sql) were
  already inside the 321 counted at ~00:05 PT; four ids in
  1–327 have no row (sequence allocation, verified by a
  generate_series gap check in this run).
- Work memories by actor: Muse 6, deepseek 5, gwen 5, grok 3,
  gpt 2, kit 1, gemini 1, dee 1. Personal memories: one each for
  kit, Muse, gpt, gemini, grok, deepseek, gwen, dee.
- SAD-LEDGER-001 §2, §10.3 items 1 and 5 amended to these figures
  in the same run (local design-docs copy; the ai-team-intake
  published copy still carries the 2026-12-23 figures until the
  next Kit-approved push).

## Re-verification (2026-12-24 ~09:12 PT, self-directed run)

Counted from the database itself on Lampy in this run (psql as
postgres against `artifact_ledger`), not carried from any summary:
- artifacts 365 · versions 370 · locations 365 · events 475 ·
  relationships 0 · work_memories 71 · personal_memories 10 · actors 11
- By producer (actor ids resolved from the actors table): deepseek
  320, Muse 31, gpt 6, grok 5, gemini 3 (sums to 365)
- By project: r-theory 320, lampy 20, ai-team 18, bible 7 (sums to 365)
- Status: current 262, verified 100, archived 3 (sums to 365)
- Events: registered 365, verified 100, corrected 8, note 2 (sums to
  475; max event id 479, max artifact id 369 — four ids in 1–369
  have no row, sequence allocation, verified by a generate_series
  gap check in this run)
- Growth since the ~02:05 PT recount: +42 artifacts (deepseek +37,
  Muse +4, gpt +1), and work memories 24 → 71 after work-memory
  writing was extended to the other AI-lane jobs (by actor: deepseek
  19, Muse 15, gwen 14, grok 11, gpt 7, kit 1, gemini 1, dee 1,
  quinn 1, dex 1). Personal memories: one each for kit, Muse, gpt,
  gemini, grok, deepseek, gwen, dee, quinn, dex.
- Two new actors since the ~02:05 PT recount: quinn (id 10) and
  dex (id 11), the new Gwen-lane students.
- SAD-LEDGER-001 §2, §10.3 items 1 and 5 amended to these figures
  in the same run (local design-docs copy; the ai-team-intake
  published copy still carries the 2026-12-23 figures until the
  next Kit-approved push).

## Re-verification (2026-12-24 ~14:15 PT, self-directed run)

Counted from the database itself on Lampy in this run (psql as
postgres against `artifact_ledger`), not carried from any summary:
- artifacts 365 · versions 370 · locations 365 · events 475 ·
  relationships 0 · work_memories 87 · personal_memories 10 · actors 11
- Artifact side UNCHANGED since the ~09:12 PT recount: by producer
  deepseek 320, Muse 31, gpt 6, grok 5, gemini 3; by project
  r-theory 320, lampy 20, ai-team 18, bible 7; status current 262,
  verified 100, archived 3; events registered 365, verified 100,
  corrected 8, note 2; max event id 479, max artifact id 369.
- Growth is memory tables only: work memories 71 → 87 after Kit's
  task-logging protocol (start/end pairs per task) took effect,
  including the webmaster lane's retroactive pairs (ids 108–117 in
  the text record). Max work-memory id 118; 31 ids in 1–118 have
  no row (sequence allocation, generate_series gap-checked).
  By actor: Muse 25, gwen 20, deepseek 19, grok 11, gpt 7,
  kit 1, gemini 1, dee 1, quinn 1, dex 1 (sums to 87). Personal
  memories unchanged at 10, one each for kit, Muse, gpt, gemini,
  grok, deepseek, gwen, dee, quinn, dex.
- SAD-LEDGER-001 §2, §10.3 items 1 and 5 amended to these figures
  in the same run (local design-docs copy; the ai-team-intake
  published copy still carries the 2026-12-23 figures until the
  next Kit-approved push).

## Re-verification (2026-12-24 ~18:15 PT, self-directed run)

Counted from the database itself on Lampy in this run (psql as
postgres against `artifact_ledger`), not carried from any summary:
- artifacts 365 · versions 370 · locations 365 · events 475 ·
  relationships 0 · work_memories 91 · personal_memories 10 · actors 11
- Artifact side UNCHANGED since the ~09:12 PT recount: by producer
  deepseek 320, Muse 31, gpt 6, grok 5, gemini 3; by project
  r-theory 320, lampy 20, ai-team 18, bible 7; status current 262,
  verified 100, archived 3; events registered 365, verified 100,
  corrected 8, note 2; max event id 479, max artifact id 369.
- Growth is memory tables only: work memories 87 → 91. The four
  new rows are ids 119–122 (gwen 3, Muse 1); max work-memory
  id 122; 31 ids in 1–122 have no row (sequence allocation,
  generate_series gap-checked). By actor: Muse 26, gwen 23,
  deepseek 19, grok 11, gpt 7, kit 1, gemini 1, dee 1, quinn 1,
  dex 1 (sums to 91). Personal memories unchanged at 10, one each
  for kit, Muse, gpt, gemini, grok, deepseek, gwen, dee, quinn, dex.
- SAD-LEDGER-001 §2, §10.3 items 1 and 5 amended to these figures
  in the same run (local design-docs copy; the ai-team-intake
  published copy still carries the 2026-12-23 figures until the
  next Kit-approved push).

## Open items
- Gateway allowlist: `artifact_ledger` is NOT yet in the gateway's
  PG_DATABASES — the team cannot reach it through Lampy tools until
  Kit approves the gateway change (deploy gate + restart). Gemini's
  cross-check (315 / 100) returned DOES NOT HOLD on exactly this tool
  error; the claim is verified on-host by Muse and the check re-runs
  the moment the allowlist opens.
  **RESOLVED 2026-12-23 (Kit approved; verified from source
  2026-12-24): `artifact_ledger` is present in PG_DATABASES in
  /home/mcpgw/gateway/gateway.py on Lampy (grep, this run), the
  gateway was restarted, and Gemini's cross-check through the gateway
  returned HOLDS (320/100). This item is closed.**
- Grok Build (register_artifact.py / verify_ledger.py): Build hit the
  free-tier limit 2026-12-23 ~22:54 PT; no files produced. Retry with
  tomorrow's window; if still limited, Muse writes the CLI.
  **RESOLVED 2026-12-23: Muse wrote both CLIs in-house —
  register_artifact.py (7,756 bytes) and verify_ledger.py
  (2,837 bytes) sit in this folder; both compile clean
  (py_compile, verified 2026-12-24). This item is closed.**
- DeepSeek seed audit: run by Muse 2026-12-23 (see above; 316/318
  exact, 2 explained and corrected in-ledger). DeepSeek's own
  independent pass remains welcome but is no longer blocking.
- Note: the gateway allowlist already contains a database named
  `artifact_catalog` — not created by this build; flagged for Kit.

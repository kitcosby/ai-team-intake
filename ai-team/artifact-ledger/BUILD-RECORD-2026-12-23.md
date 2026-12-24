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

## Open items
- Gateway allowlist: `artifact_ledger` is NOT yet in the gateway's
  PG_DATABASES — the team cannot reach it through Lampy tools until
  Kit approves the gateway change (deploy gate + restart). Gemini's
  cross-check (315 / 100) returned DOES NOT HOLD on exactly this tool
  error; the claim is verified on-host by Muse and the check re-runs
  the moment the allowlist opens.
- Grok Build (register_artifact.py / verify_ledger.py): Build hit the
  free-tier limit 2026-12-23 ~22:54 PT; no files produced. Retry with
  tomorrow's window; if still limited, Muse writes the CLI.
- DeepSeek seed audit: run by Muse 2026-12-23 (see above; 316/318
  exact, 2 explained and corrected in-ledger). DeepSeek's own
  independent pass remains welcome but is no longer blocking.
- Note: the gateway allowlist already contains a database named
  `artifact_catalog` — not created by this build; flagged for Kit.

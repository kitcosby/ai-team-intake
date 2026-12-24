# Artifact Ledger — design brief (2026-12-23, Kit's order)

## Purpose
One Lampy PostgreSQL database that holds a ledger of ALL the team's
artifacts — every document, script, manifest, report, dataset, and
record the team produces — referenceable by everybody through Lampy
(the gateway's pg_query / pg_write surface). A ledger, not just a
catalog: registrations and later events (verification, correction,
supersession) are append-only history.

## Requirements
- Every artifact gets a stable human slug + numeric id.
- Producer attribution: kit / Muse / gpt / gemini / grok / deepseek /
  gwen / system (actors table, kind human/ai/system).
- Where it lives: host (vm / lampy / laptop / github) + location
  (path or URL). Content hash (sha256) + size so any copy can be
  verified against the ledger.
- Status lifecycle: draft → current → verified → shipped, plus
  superseded / archived. Supersession is a link, not a deletion.
- Project grouping: lampy / bible / r-theory / genealogy / ai-team /
  general (free text, conventional values).
- Events ledger: registered / verified / corrected / superseded /
  moved / note, with actor + timestamp. Append-only.
- Read access for the whole team via the gateway (mcp_ro SELECT).
  Writes are deliberate (registration script or pg_write), never
  silent.
- Verification standard (team rule): a count or status is only ever
  stated from the database itself, never carried from a summary.

## Schema (v1, as built)
actors(id, name UNIQUE, kind, note)
artifacts(id, slug UNIQUE, title, kind, project, host, location,
  sha256, size_bytes, status, summary, produced_by→actors,
  supersedes_id→artifacts, artifact_date, registered_at,
  registered_by→actors, tags text[])
artifact_events(id, artifact_id→artifacts, event, actor→actors,
  note, at)
Views: v_current_artifacts, v_counts_by_actor, v_counts_by_project.

## Seed
The existing body of work: ~/workspace/ai-team/** and the DeepSeek
deliverables (~/workspace/deepseek/deliverables/**), each registered
with its real sha256/size from disk, producer from the record,
registered_by Muse. DeepSeek's lane audits the seed afterwards
(ledger export vs filesystem — a discrepancy manifest is exactly
its job shape).

## Team roles on this build (Kit: "with the team")
- GPT: design review of this brief + schema (artifact pasted in).
- Grok Build: the registration/verification CLI (register_artifact.py,
  verify_ledger.py) — code-reviewed and test-run by Muse.
- Gemini: one-claim cross-check after the build (ledger count vs
  filesystem count, HOLDS / DOES NOT HOLD).
- DeepSeek: seed audit manifest (discrepancies only).
- Muse: schema, build, seed, verification, integration.

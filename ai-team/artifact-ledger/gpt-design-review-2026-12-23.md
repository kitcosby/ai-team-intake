# GPT design review — artifact_ledger (2026-12-23)
Chat: https://chatgpt.com/c/6b2cc1cb-9384-83e8-b820-397212a17ab4
Reviewer: GPT (design/review lane), artifact pasted in. Full text as returned.

## Verdict
Schema is a good starting point but not safe to freeze. Three structural
problems: (1) artifact identity and artifact content are conflated;
(2) the event ledger records that something happened but cannot
necessarily reconstruct what happened; (3) no defined distinction
between an artifact, its revisions, and its physical copies.

## P0 corrections (expensive to retrofit)
- Separate artifacts from immutable versions (artifact_versions:
  own sha256/size per version; content changes create a new version,
  never an edit).
- Separate versions from physical locations (artifact_locations:
  one version, many copies; UNIQUE(host, canonical_location)).
- Slug + numeric id stay the identity; sha256 is a verification and
  dedup mechanism, NOT an identity (identical bytes can be two
  artifacts; one artifact can have many hashes over its life).
- Events need before_values / after_values (JSONB) + correlation_id;
  notes alone cannot reconstruct a correction.
- Relationships table (supersedes / duplicate_of / derived_from /
  references / implements) instead of only supersedes_id; no
  auto-merge of duplicates — detect, record, let an authorized actor
  decide; supersession never deletes the predecessor.
- Append-only must be ENFORCED: revoke UPDATE/DELETE, trigger as
  defense in depth, DB-side timestamps.
- Status change + its event must commit in one transaction.

## P1
- Controlled vocabularies: projects and hosts as reference tables
  (free text fragments counts: r-theory vs r_theory vs R Theory).
- Status transition matrix (draft→current/archived; current→verified/
  draft/archived; verified→shipped/current/archived; shipped→archived;
  archived→current only via restoration event; any→superseded via
  relationship operation).
- Verification is an explicit event tied to a version: method, actor,
  expected vs observed hash, result — a bare 'verified' status can go
  stale silently.
- Import batch provenance (batch id on every seed registration);
  distinguish registered / skipped-duplicate / failed / ambiguous;
  do not manufacture source dates (artifact_date ambiguity: created vs
  modified vs document date — allow unknown).
- Distinguish produced_by / registered_by / verified_by / event actor.
- Actors need an immutable actor_key + active flag, not just a name.

## P2
- media_type, external_reference (PRs/commits), derived reporting
  views (counts by producer vs by registrar vs events by actor —
  three different metrics), periodic signed ledger checkpoints for
  tamper evidence (reserve the design space).
- Permanent reference format ART-000123 alongside the slug.

## Four questions the ledger must answer without anyone's recollection
What is this artifact? (identity) — What exactly are its contents?
(version + checksum) — Where can I retrieve it? (location) — How did
it get into its present state? (event history).

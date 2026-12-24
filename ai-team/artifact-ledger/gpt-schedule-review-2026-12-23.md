# GPT review — artifact ledger scheduled tasks (2026-12-23)
Chat: https://chatgpt.com/c/6b2cc1cb-9384-83e8-b820-397212a17ab4

Verdict: approve the five-task design with amendments. Governing
principle (GPT's words): "Discovery, registration, verification, and
correction are four different operations. They must not silently
become interchangeable."

Adopted by Muse (team lead) the same night:
- Sweep: exclusion patterns + file-stability check + idempotency
  stated explicitly + unknown kinds QUEUED (reported, not registered)
  + per-sweep import batch (already in the body as SWEEP-<date>).
- Verification: read-only (already), failure must alert (already),
  plus: check the ledger for existing corrected/note events on a
  mismatching artifact and label it previously-explained instead of
  re-alarming weekly.
- Gemini cross-check: MONTHLY, not weekly — it is an access-path and
  reporting check (an independent reader), not an integrity audit;
  claim = artifacts + versions + verified counts from one snapshot.
- DeepSeek reconciliation: event-driven, read-only (unchanged plan).
- Monthly checkpoint STRENGTHENED: consistent snapshot + event
  watermark (highest included event id) so registering the checkpoint
  afterward creates no circularity; manifest carries checkpoint_id,
  database, schema version, watermark, event count, timestamp,
  export sha256, signature algorithm + key id + signature; private
  key NEVER in the database or gateway-reachable; laptop copy holds
  the signed evidence.
- NEW (GPT's addition): quarterly checkpoint restoration test —
  restore the latest checkpoint into an isolated scratch database,
  verify signature + hash + counts, record the result, no production
  changes.
- Task-run outcomes: a task must never report PASS on exit code
  alone; failure to run is an alert, never a clean run.

# GPT assignment queue — team-lead lane (opened 2026-12-23, Kit approved both)

Rule for all GPT work: paste the artifact into the prompt; never ask GPT to
retrieve its own prior work. Design and verdicts only — no execution.

## 1. Bible PG sync-and-retire plan — PLAN DELIVERED + SYNC EXECUTED 2026-12-23
Plan received and saved: ~/workspace/ai-team/gpt-bible-pg-sync/
(PLAN-SUMMARY-2026-12-23.md + full transcript PDF). Verse-total question
settled from source (42,086 authoritative; +718 = 4 Ezra core). Kit ruled
"Proceed with sync" 2026-12-23 12:23 PT; the sync (plan Steps 0–4) was
executed and verified the same day — bible and bible_search_prod_20261111
now at 89 / 42,086, old copies preserved as bible_gen66_20261223 /
bible_search_prod_gen66_20261223. Record:
~/workspace/ai-team/bible-pg-sync/SYNC-RECORD-2026-12-23.md.
Retirement of the five dated copies remains a separate Kit ruling.
Design a plan (for Kit's ruling, no execution) to bring the Lampy PostgreSQL
bible tier forward from 66 books / 31,311 verses to the current corpus
generation, and to retire the copies that should not survive. Input: Gemini's
verified inventory of all 12 bible-named PG databases (pasted into the prompt).
Deliverable: per-database disposition (sync / retire / leave), sequencing,
risks, and a verification standard in the RB-01 sense (a sync counts only when
verified from the target side).

## 2. REQ-001 patch review — QUEUED, waiting on Grok's patch
When Grok's REQ-001 patch + regression test arrive (retry cron
`grok-req001-patch-retry`, Thu 2026-12-24 ~07:47 PT), dispatch an independent
GPT review: patch text + the verified root cause + acceptance criteria pasted
in. Verdict wanted: does the patch satisfy the criteria (terminal "completed"
only on redemption; issued-but-unredeemed safely re-drivable; never two live
codes; lock discipline preserved), and any defect GPT can find. Muse applies
and test-runs regardless; GPT's review is the second mind, not the gate.

## Standing, not in this queue
- Legacy disposition pass: GPT's job, but runs only on his mail-loop surface
  where inbox_legacy_disposition is exposed (browser session lacks it;
  inventory from the browser read 290 messages + 1 ack, 0 dispositioned).

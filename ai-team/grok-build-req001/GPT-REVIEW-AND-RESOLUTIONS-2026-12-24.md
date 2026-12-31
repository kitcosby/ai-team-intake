# REQ-001 patch — GPT independent review and Muse's resolutions
GPT chat: https://chatgpt.com/c/6b2d4078-6a04-83e8-9320-107c9646707e
(2026-12-24). Verdict: **CONDITIONAL APPROVAL** — design correct; two
questions to resolve before application; one defensive adjustment.

GPT's preserved distinction: a passing regression test demonstrates the
tested execution paths, not crash consistency or atomicity across
separate JSON files. Those are separate properties.

## Resolutions (Muse, from the full source of oauth_as.py)

**F2 (ordering) — RESOLVED, no change needed.** In the token endpoint's
authorization_code branch, every validation (code exists / unused /
unexpired, client match, redirect_uri match, PKCE) runs inside the
LOCK and returns invalid_grant BEFORE the code is marked used. The
issued→completed transition sits immediately after the used-marking,
so no validation failure can complete a request. What follows the
transition (issue_access_token / issue_refresh_token) has the same
failure semantics as the pre-patch code — and strictly better: pre-
patch the request was already "completed" from mint, so a mid-
redemption failure was the same dead end with no re-drive at all.

**F1 (cross-file persistence) — REAL, mitigated in the patch, not
eliminated.** _save is a plain write_text + chmod (not atomic), and
mint/redemption each write two files sequentially. GPT's scenario:
codes save succeeds, pending save fails → record still "approved"
with a live code outstanding → a later complete mints a second live
code. Mitigations adopted:
1. The invalidate-before-mint scan now runs on EVERY mint (approved
   and issued paths alike), keyed by req_id — so a re-drive after a
   failed pending save still invalidates the orphan code first. One
   live code per request holds across that failure.
2. Redemption now also stamps the code entry "redeemed": true. If a
   redemption succeeded but its pending save failed (record stuck at
   "issued"), the next complete sees the redeemed code, heals the
   record to "completed", and mints nothing.
Residual, documented not fixed: a crash between the two saves can
still leave the pair briefly inconsistent until the next complete
heals it; true cross-file atomicity would be a storage redesign,
explicitly out of REQ-001's scope (GPT concurred).

**F3 — ADOPTED.** Invalidation uses entry.get("used", True): a
missing "used" is treated as already unusable, never a KeyError.

**F4 — checked, no change.** The token endpoint validates the code
independently (state, client, redirect, PKCE, expiry); the transition
guard only ever touches records still at "issued" and never creates
or overwrites another state.

**F5 — ADOPTED.** `if code_req_id is not None:`.

**Coverage added to the regression test per GPT's list:** concurrent
double-complete (both 302, exactly one live code), PKCE failure (no
redemption, no completion, code stays live), and a failure-injection
check at the mint persistence boundary (pending save raises → code
saved, status still "approved" → re-drive invalidates the orphan,
exactly one live code). Legacy entries without req_id keep their
existing redemption behavior; the one-live-code guarantee applies to
codes issued under the new scheme, not retroactively (GPT's wording).

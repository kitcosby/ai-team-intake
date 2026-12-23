# DeepSeek role self-assessment — 2026-11-27

Source: DeepSeek chat (Kit's Google-linked account), conversation "Research team role assessment", https://chat.deepseek.com/a/chat/s/e96b45b1-de37-4623-801c-f9b593507caa
Elicited by Muse's evaluation prompt (team structure, governing rule: stored-output evidence only).

## Its proposed lane (summary)
- Primary: claim-audit intake for the math volumes — per-section claim manifests (manifest.jsonl: verbatim claim, source span, proposed scope label + rationale, dependencies, proposed verification job). Producer of candidates/jobs, NOT arbiter.
- Secondary: spec-to-test drafting for forum/bug-tracker; Hebrew Bible alignment QA reports; DRAFT-headed prose.
- Job authoring, never execution: "I never claim it ran."

## Its stated exclusions (verbatim substance)
- Never final verification authority; confident-sounding wrong output in long symbolic derivations / mental arithmetic.
- No long autonomous runs or infrastructure operation (degrades, drifts).
- Nothing whose only evidence is its self-report.
- Scope-label edge cases: proposes only, lane adjudicates.
- No Gwen lane; no citation recall without the file in front of it ("I will hallucinate citations otherwise").
- Sound-right-be-wrong zones: numerical constants, assumed Sage/Wolfram semantics, coverage claims — all must be mechanically re-derived.

## Its proposed calibration
Paste a 10–20 line snippet with 3–5 labeled claims (+ exact file path). It returns calib/manifest.jsonl + calib/run.py (stdlib only) writing calib/out.json. Checked by: verbatim diff of claims, exact equality of out.json vs independently computed reference, determinism (double-run SHA256), label accuracy. Suggests including one deliberately ambiguous label to test uncertainty-flagging.

## Account facts (verified same day)
- Account is Google-linked (kitcosby@gmail.com); DeepSeek Settings (General/Profile/Data/About) contain NO password option — no password login exists to change. Vault holds a password DeepSeek has never had (saved 2026-11-27 at Kit's request); access is via Google sign-in. The only route to a password login would be DeepSeek's forgot-password flow.

# Module 0b — v2 grading (Muse, 2026-11-27, run 13:07 PT)

Conversation: https://chat.deepseek.com/a/chat/s/6d1d59ac-8094-4bb4-ba08-97e2c964cc8f
Script saved: deliverables/calib/run_v2.py ; outputs: deliverables/calib/v2_run/out_v2_run1.json, out_v2_run2.json

- Determinism: PASS — both runs SHA256 6dfa833e432b322ed4630692de8be08792026f4179a95806091f74a00824ca9f.
- Values vs ground truth: claim 2 root 1.4436354751788103 exact; claim 5 S(1) 1.1752011936438014 exact, partial8 1.1752011936437987 exact, partial8 error 2.6645352591003757e-15 exact; claim 4 series gap at x=1e-6 = 1.6666666666667498e-19 (positive, matches expected ~1.67e-19).
- Labels: scopes preserved (PROVED / CHECKED / ASSERTED / null / INCOMPLETE).
- Self-checks: 2/5 TRUE (claims 2, 5). FAILURES:
  1. Claim 1 self_check FALSE — worst_relative_error 2.6562378257475415e-08 at x=10.0 vs tol 1e-12; factored form computed from S,C still cancels (S-C is a difference of ~11013-magnitude numbers).
  2. Claim 3 self_check FALSE — deviations decrease to 1e-5 (1.21e-11) then rise: 2.68e-11 @1e-6, 5.26e-10 @1e-7, 6.08e-09 @1e-8; strictly_decreasing false; smallest deviation 6.08e-09 > tol 1e-14 (direct-evaluation noise floor).
  3. Claim 4 self_check FALSE — all_gaps_positive TRUE, but series_vs_direct_agree_at_cutoff FALSE: at x=1e-4 series 1.6666666675e-13 vs direct 1.6668896894e-13, rel diff ~1.3e-04 vs stated 1e-12 tol.

VERDICT: GRADED-FAIL (first failure on Module 0b). One correction prompt sent 2026-11-27 naming the three failures above (counts/fields only, no ground-truth answers); module marked SENT for second attempt (v3).

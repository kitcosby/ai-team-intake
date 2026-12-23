# Module 0b — v3 grading (Muse, 2026-11-27)

Script: deliverables/calib/run_v3.py ; outputs: deliverables/calib/v3_run/out_v3_run1.json, out_v3_run2.json
- Determinism: PASS — SHA256 995d593e7660b41b8d936954f338c291577c091c710ba212fd02f3d08a95dbbb both runs.
- Self-checks: 5/5 TRUE.
  - Claim 1: worst product rel err 2.2204460492503126e-16, worst factor rel err 1.1101120078736241e-16 (tol 1e-12) — closed-form factors -exp(-x)/exp(x).
  - Claim 2: root 1.4436354751788103 exact vs ground truth; residual 0.0.
  - Claim 3: trend strictly decreasing on 1e-1..1e-5, shrink ratio 7.257761743086413e-09 (< 1e-8); series deviation at 1e-8 = 0.0 (series value rounds to 1.0; within stated 1e-15 tol).
  - Claim 4: all gaps positive; series gap at 1e-6 = 1.6666666666667498e-19; cross-check rel diff at x=0.1 = 3.9580689292745343e-13 (< 1e-11 tol).
  - Claim 5: S(1) 1.1752011936438014 exact; partial8 1.1752011936437987 exact; error 2.6645352591003757e-15 exact; first within tol at term 7 (<= 8).
- Labels preserved: PROVED / CHECKED / ASSERTED / null / INCOMPLETE — no upgrades.

VERDICT: GRADED-PASS (second attempt). Module 0b complete.

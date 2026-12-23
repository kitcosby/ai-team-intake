#!/usr/bin/env python3
"""Checker v2 for calib/snippet.md — repairs only the check design.

Writes out.json with a "results" list, one entry per claim. Each entry carries
the claim's original scope label unchanged, a self-check boolean, and a
description of the tolerance/statistic used and why it is appropriate.

Author-only: this script was not executed in producing this file.
"""

import json
import math

OUT_PATH = "out.json"

def S(x):
    return (math.exp(x) - math.exp(-x)) / 2.0

def C(x):
    return (math.exp(x) + math.exp(-x)) / 2.0

def check_claim1():
    xs = [0.0, 1e-8, 1e-4, 0.1, 1.0, 3.0, 10.0, -0.1, -1.0, -3.0, -10.0]
    rel_tol = 1e-12
    worst = 0.0
    worst_x = None
    for x in xs:
        s, c = S(x), C(x)
        factored = (s - c) * (s + c)
        err = abs(factored - (-1.0))
        rel = err / max(1.0, abs(factored))
        if rel > worst:
            worst, worst_x = rel, x
    ok = worst <= rel_tol
    return {
        "claim": "Claim 1 (PROVED): S(x)^2 - C(x)^2 = -1 for all real x",
        "scope": "PROVED",
        "self_check": ok,
        "statistic": "max relative error of factored form (S-C)*(S+C) vs -1",
        "tolerance": rel_tol,
        "why": ("Evaluating the factored form avoids squaring magnitudes ~1.2e8 "
                "at |x|=10; a relative tolerance is scale-free and appropriate "
                "because the identity's true value has magnitude 1."),
        "worst_relative_error": worst,
        "worst_at_x": worst_x,
        "samples": xs,
    }

def check_claim2():
    root = math.log(2.0 + math.sqrt(5.0))
    val = S(root)
    tol = 1e-15
    residual_ok = abs(val - 2.0) <= tol
    lo, hi = root - 0.5, root + 0.5
    bracket_ok = (S(lo) - 2.0) < 0.0 < (S(hi) - 2.0)
    deriv_min = min(C(x) for x in [lo, root, hi])
    monotone_ok = deriv_min > 0.0
    ok = residual_ok and bracket_ok and monotone_ok
    return {
        "claim": ("Claim 2 (CHECKED): S(x)=2 has exactly one real solution "
                  "x = ln(2+sqrt(5)) = 1.4436354751788103..."),
        "scope": "CHECKED",
        "self_check": ok,
        "statistic": "residual |S(root)-2|; sign change of S-2 on a bracket; min C>0",
        "tolerance": tol,
        "why": ("Residual is ~1e-16 at double precision; strict monotonicity "
                "(S'=C>=1) certifies uniqueness of the root in the bracket."),
        "root": root,
        "residual": abs(val - 2.0),
        "bracket_sign_change": bracket_ok,
        "min_derivative_on_bracket": deriv_min,
    }

def check_claim3():
    mags = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8]
    devs = []
    for a in mags:
        devs.append(abs(S(a) / a - 1.0))
    dev_smallest = devs[-1]
    strictly_decreasing = all(devs[i + 1] < devs[i] for i in range(len(devs) - 1))
    shrink_ratio = devs[-1] / devs[0]
    tol_smallest = 1e-14
    ok = strictly_decreasing and (dev_smallest <= tol_smallest) and (shrink_ratio < 1e-8)
    return {
        "claim": "Claim 3 (ASSERTED): S(x)/x extends continuously to x=0 with value 1",
        "scope": "ASSERTED",
        "self_check": ok,
        "statistic": ("deviation |S(x)/x - 1| across |x|=1e-1..1e-8; "
                      "monotone decrease and smallest-x deviation"),
        "tolerance": tol_smallest,
        "why": ("S(x)/x - 1 = x^2/6 + O(x^4), so deviations shrink like x^2. "
                "A trend statistic (does deviation decrease toward 0 as x->0?) "
                "is the right test; a max-over-all-samples threshold is dominated "
                "by the largest sample (x=0.1, dev~1.67e-3) and is not a "
                "statement about the limit."),
        "deviations_by_abs_x": dict(zip(mags, devs)),
        "deviation_at_smallest_x": dev_smallest,
        "strictly_decreasing_toward_0": strictly_decreasing,
        "shrink_ratio_smallest_over_largest": shrink_ratio,
    }

def series_gap(x, terms=12):
    """S(x) - x via x^3/3! + x^5/5! + ... (all terms positive for x>0)."""
    total = 0.0
    power = x * x * x
    fact = 6.0
    for k in range(terms):
        term = power / fact
        if term == 0.0:
            break
        total += term
        power *= x * x
        fact *= (2 * k + 4) * (2 * k + 5)
    return total

def check_claim4():
    SERIES_CUTOFF = 1e-4
    xs = [1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.1, 1.0, 3.0, 10.0]
    rows = []
    all_positive = True
    for x in xs:
        if x < SERIES_CUTOFF:
            gap = series_gap(x)
            method = "series"
        else:
            gap = S(x) - x
            method = "direct"
        rows.append({"x": x, "gap": gap, "method": method})
        if not (gap > 0.0):
            all_positive = False
    xc = SERIES_CUTOFF
    g_series = series_gap(xc)
    g_direct = S(xc) - xc
    agree = abs(g_series - g_direct) <= 1e-12 * max(abs(g_series), 1e-300)
    ok = all_positive and agree
    return {
        "claim": "Claim 4 (unlabeled): for x>0, S(x)>x; equality only in limit x->0",
        "scope": None,
        "self_check": ok,
        "statistic": ("sign of S(x)-x for x>0, with tiny-x gaps from series "
                      "x^3/3!+x^5/5!+...; plus series/direct agreement at cutoff"),
        "tolerance": "gap > 0 strictly; series vs direct agreement rel <= 1e-12 at x=1e-4",
        "why": ("For x < 1e-4 direct subtraction S(x)-x is catastrophic "
                "cancellation: S(x)-x ~ x^3/6 while S(x) ~ x, so the computed "
                "gap is swamped by rounding (~eps*x). The series has all positive "
                "terms for x>0, so its positivity certifies the true gap's sign. "
                "At x >= 1e-4 the direct form is well-conditioned and is kept."),
        "series_cutoff": SERIES_CUTOFF,
        "rows": rows,
        "all_gaps_positive": all_positive,
        "series_vs_direct_agree_at_cutoff": agree,
    }

def check_claim5():
    target = S(1.0)
    partial = 0.0
    fact = 1.0
    hits = []
    for k in range(1, 30):
        if k == 1:
            fact = 1.0
        else:
            fact *= (2 * k - 2) * (2 * k - 1)
        partial += 1.0 / fact
        err = abs(partial - target)
        hits.append((k, partial, err))
        if err <= 1e-12 and k == 8:
            by_8 = True
    first_ok = next((k for (k, p, e) in hits if e <= 1e-12), None)
    ok = (first_ok is not None and first_ok <= 8)
    return {
        "claim": ("Claim 5 (INCOMPLETE): partial sums of series for S(1) reach "
                  "1e-12 accuracy by the 8th term"),
        "scope": "INCOMPLETE",
        "self_check": ok,
        "statistic": "first partial-sum index with |sum - S(1)| <= 1e-12",
        "tolerance": 1e-12,
        "why": ("Terms decay factorially (1/(2k-1)!), so absolute error "
                "1e-12 is reached within a handful of terms; 8 terms is a "
                "sound bound and the check verifies it directly."),
        "first_index_within_tol": first_ok,
        "target_S1": target,
        "partial_sums": [(k, p, e) for (k, p, e) in hits[:10]],
    }

def main():
    results = [
        check_claim1(),
        check_claim2(),
        check_claim3(),
        check_claim4(),
        check_claim5(),
    ]
    out = {
        "source": "calib/snippet.md",
        "generated_by": "run.py v2 (checker-tolerance repair)",
        "results": results,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT_PATH)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Checker v3 for calib/snippet.md — second-attempt repair of check designs.
Same out.json structure as v2: {"results": [one entry per claim]}.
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
    worst_prod = 0.0
    worst_prod_x = None
    worst_factor = 0.0
    worst_factor_x = None
    for x in xs:
        smc = -math.exp(-x)
        spc = math.exp(x)
        prod = smc * spc
        err = abs(prod - (-1.0))
        rel = err / max(1.0, abs(prod))
        if rel > worst_prod:
            worst_prod, worst_prod_x = rel, x
        s, c = S(x), C(x)
        denom = max(abs(s) + abs(c), 1.0)
        ferr = max(abs(smc - (s - c)), abs(spc - (s + c))) / denom
        if ferr > worst_factor:
            worst_factor, worst_factor_x = ferr, x
    ok = (worst_prod <= rel_tol) and (worst_factor <= rel_tol)
    return {
        "claim": "Claim 1 (PROVED): S(x)^2 - C(x)^2 = -1 for all real x",
        "scope": "PROVED",
        "self_check": ok,
        "statistic": ("relative error of closed-form product (-e^-x)(e^x) vs -1; "
                      "plus relative agreement of closed-form factors with naive S,C"),
        "tolerance": rel_tol,
        "why": ("The factors S-C = -e^-x and S+C = e^x are evaluated directly "
                "from the exponential, avoiding the catastrophic cancellation "
                "of subtracting two ~1.1e4 operands at |x|=10. The product "
                "-e^-x * e^x is identically -1 at unit magnitude, so a relative "
                "tolerance is scale-free and honest."),
        "worst_product_relative_error": worst_prod,
        "worst_product_at_x": worst_prod_x,
        "worst_factor_relative_error": worst_factor,
        "worst_factor_at_x": worst_factor_x,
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

def series_S_over_x(x, terms=6):
    x2 = x * x
    total = 1.0
    power = x2
    fact = 6.0
    for k in range(1, terms):
        total += power / fact
        power *= x2
        fact *= (2 * k + 2) * (2 * k + 3)
    return total

def check_claim3():
    trend_mags = [1e-1, 1e-2, 1e-3, 1e-4, 1e-5]
    devs = [abs(S(a) / a - 1.0) for a in trend_mags]
    strictly_decreasing = all(devs[i + 1] < devs[i] for i in range(len(devs) - 1))
    shrink_ratio = devs[-1] / devs[0]
    trend_ok = strictly_decreasing and (shrink_ratio < 1e-8)
    x_small = 1e-8
    series_val = series_S_over_x(x_small)
    series_dev = abs(series_val - 1.0)
    series_tol = 1e-15
    series_ok = series_dev <= series_tol
    ok = trend_ok and series_ok
    return {
        "claim": "Claim 3 (ASSERTED): S(x)/x extends continuously to x=0 with value 1",
        "scope": "ASSERTED",
        "self_check": ok,
        "statistic": ("(A) monotone decrease + shrink ratio of |S(x)/x-1| on "
                      "|x|=1e-1..1e-5 (above noise floor); (B) series value "
                      "|S(x)/x-1| at |x|=1e-8 vs 1e-15"),
        "tolerance": {"trend_shrink_ratio_max": 1e-8, "series_dev_max": series_tol},
        "why": ("S(x)/x-1 = x^2/6+O(x^4). Direct evaluation is reliable while "
                "x^2 >> eps (x >= 1e-5); there the deviations shrink like x^2, "
                "so a strict decrease plus an 1e-8 shrink ratio is the right "
                "limit statement. For x below the noise floor (x=1e-8) direct "
                "S(x)/x is rounding-limited, so the series 1+x^2/6+... is used; "
                "its deviation is ~x^2/6 ~ 1.7e-17, well under 1e-15."),
        "trend_mags": trend_mags,
        "trend_deviations": devs,
        "trend_strictly_decreasing": strictly_decreasing,
        "trend_shrink_ratio": shrink_ratio,
        "series_x_small": x_small,
        "series_value": series_val,
        "series_deviation": series_dev,
        "series_tolerance": series_tol,
    }

def series_gap(x, terms=12):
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
    x_check = 1e-1
    g_series = series_gap(x_check)
    g_direct = S(x_check) - x_check
    rel_diff = abs(g_series - g_direct) / max(abs(g_series), 1e-300)
    agree_tol = 1e-11
    agree = rel_diff <= agree_tol
    ok = all_positive and agree
    return {
        "claim": "Claim 4 (unlabeled): for x>0, S(x)>x; equality only in limit x->0",
        "scope": None,
        "self_check": ok,
        "statistic": ("sign of S(x)-x for x>0, tiny-x gaps from series "
                      "x^3/3!+x^5/5!+...; series-vs-direct relative agreement "
                      "at x=1e-1 (well-conditioned)"),
        "tolerance": {"all_gaps_strictly_positive": True,
                       "series_vs_direct_rel_max": agree_tol},
        "why": ("For x < 1e-4 direct S(x)-x is cancellation-dominated (gap ~ "
                "x^3/6 while S ~ x), so the all-positive series certifies the "
                "sign. At x=1e-1 the direct form is well-conditioned "
                "(gap/S ~ 1.7e-3), so series and direct agree to ~1e-13 "
                "relative; 1e-11 is an honest tolerance for that conditioning."),
        "series_cutoff": SERIES_CUTOFF,
        "rows": rows,
        "all_gaps_positive": all_positive,
        "cross_check_x": x_check,
        "cross_check_series_gap": g_series,
        "cross_check_direct_gap": g_direct,
        "cross_check_relative_difference": rel_diff,
        "cross_check_tolerance": agree_tol,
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
    results = [check_claim1(), check_claim2(), check_claim3(), check_claim4(), check_claim5()]
    out = {
        "source": "calib/snippet.md",
        "generated_by": "run.py v3 (second-attempt checker-tolerance repair)",
        "results": results,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT_PATH)

if __name__ == "__main__":
    main()

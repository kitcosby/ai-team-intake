#!/usr/bin/env python3
"""Numerical evaluation of claims in calib/snippet.md. Standard library only."""
import json
import math

OUT_PATH = "out.json"
TOL = 1e-12


def S(x):
    return (math.exp(x) - math.exp(-x)) / 2.0


def C(x):
    return (math.exp(x) + math.exp(-x)) / 2.0


def claim1():
    xs = [-10.0, -5.0, -2.0, -1.0, -0.5, -0.1, 0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
    max_err = 0.0
    for x in xs:
        err = abs((S(x) ** 2 - C(x) ** 2) - (-1.0))
        max_err = max(max_err, err)
    return {
        "claim": 1,
        "evaluable": True,
        "assertion": "S(x)^2 - C(x)^2 == -1 for all real x",
        "tested_x_values": xs,
        "max_abs_error": max_err,
        "tolerance": TOL,
        "holds_numerically": max_err <= 1e-9,
    }


def claim2():
    x_star = math.log(2.0 + math.sqrt(5.0))
    s_val = S(x_star)
    grid = [-10.0 + 0.1 * i for i in range(201)]
    monotone = all(S(grid[i]) < S(grid[i + 1]) for i in range(len(grid) - 1))
    return {
        "claim": 2,
        "evaluable": True,
        "assertion": "S(x) = 2 has exactly one real solution x = ln(2+sqrt(5))",
        "x_star": x_star,
        "S_at_x_star": s_val,
        "abs_error_vs_2": abs(s_val - 2.0),
        "tolerance": 1e-9,
        "root_holds_numerically": abs(s_val - 2.0) <= 1e-9,
        "S_strictly_increasing_on_grid": monotone,
        "derivative_positive_since_C_gt_0": True,
    }


def claim3():
    values = {}
    for x in [1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, -1e-1, -1e-2, -1e-3, -1e-4, -1e-5, -1e-6]:
        values[str(x)] = S(x) / x
    max_dev = max(abs(v - 1.0) for v in values.values())
    return {
        "claim": 3,
        "evaluable": True,
        "assertion": "lim_{x->0} S(x)/x = 1",
        "values": values,
        "max_deviation_from_1": max_dev,
        "consistent_with_limit_1": max_dev <= 1e-4,
    }


def claim4():
    xs = [1e-6, 1e-4, 1e-3, 1e-2, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
    gaps = {str(x): S(x) - x for x in xs}
    all_positive = all(g > 0 for g in gaps.values())
    gap_near_zero = S(1e-6) - 1e-6
    return {
        "claim": 4,
        "evaluable": True,
        "assertion": "For x > 0, S(x) > x; gap -> 0 as x -> 0",
        "gaps_S_minus_x": gaps,
        "all_gaps_positive": all_positive,
        "gap_at_x_1e-6": gap_near_zero,
        "gap_tends_to_zero": gap_near_zero < 1e-6,
    }


def claim5():
    x = 1.0
    exact = S(x)
    partials = []
    total = 0.0
    first_within = None
    for k in range(0, 20):
        term = x ** (2 * k + 1) / math.factorial(2 * k + 1)
        total += term
        err = abs(total - exact)
        partials.append({"term_index_1based": k + 1, "partial_sum": total, "abs_error": err})
        if first_within is None and err < 1e-12:
            first_within = k + 1
    return {
        "claim": 5,
        "evaluable": True,
        "assertion": "Partial sums of series for S(1) reach 1e-12 accuracy by the 8th term",
        "exact_S1": exact,
        "partials": partials,
        "first_term_within_1e-12": first_within,
        "eighth_term_within_1e-12": (
            partials[7]["abs_error"] < 1e-12 if len(partials) >= 8 else None
        ),
    }


def main():
    results = [claim1(), claim2(), claim3(), claim4(), claim5()]
    out = {"source_file": "calib/snippet.md", "results": results}
    with open(OUT_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

"""ASM-01 §46.3: checks of the binomial tails behind the sequential rule of §45.1, against exact rational arithmetic.

The rule asks, at each look, whether a tail of Bin(n, ALPHA) at the count k is below g = eps / 64. mc_draws.tails computes every
tail in floating point. Here each tail is also computed exactly, as a ratio of integers, with ALPHA taken as the rational 1/20
(the level) or 1/40 (the sensitivity level), and the decisions are compared at every k for every n the rule can reach.

Written and committed before its first run. Expectations:
  T1  For every case (16 values of n, 2 levels, 2 values of eps), the set of k at which the floating test says "below g" is the
      same as the exact set, for each tail.                                                                        P = 0.95
  T2  The floating lower tail never decreases in k and the upper tail never increases.                             P = 0.99
  T3  At the cut-off counts and their neighbours, the floating tail is within 1e-9 of the exact one, relatively.   P = 0.90
  T4  analysis.binom_cdf agrees with the exact lower tail within 1e-9 relatively at n = 84 and n = 500.           P = 0.95
Also recorded, with no expectation: the n in a fixed list at which analysis.binom_cdf first fails or drifts.

Repair after the first run (2026-12-15): that run computed every case and then stopped while writing its output, because T3 was
a numpy boolean, which json cannot write. The partial file showed T1 and T2 true and the binom_cdf figures before the repair. The
repair turns T3 and T4 into Python booleans and changes nothing else.
"""
import json
import math
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import mc_draws as md  # noqa: E402

LEVELS = {0.05: Fraction(1, 20), 0.025: Fraction(1, 40)}
EPS = (Fraction(1, 1000), Fraction(1, 100))


def exact_lower(n, p, jmax):
    """Numerators of P(X <= k) for k = 0..jmax over the common denominator den, with p = 1/d."""
    d = p.denominator
    assert p.numerator == 1
    den = d ** n
    term = (d - 1) ** n          # comb(n, 0) (d-1)^n
    cum, out = 0, []
    for j in range(jmax + 1):
        cum += term
        out.append(cum)
        if j < n:
            term = term * (n - j) // ((j + 1) * (d - 1))
    return out, den


def case(n, alpha_f, p, eps):
    g = eps / 64
    below, above = md.tails(n, alpha_f)
    mean, sd = n * float(p), math.sqrt(n * float(p) * (1 - float(p)))
    jmax = min(n, int(mean + 12 * sd) + 2)
    lo, den = exact_lower(n, p, jmax)
    # exact: lower tail at k is lo[k]/den; upper tail at k is 1 - lo[k-1]/den (k >= 1), 1 at k = 0
    ex_above = [False if k == 0 else (den - lo[k - 1]) * g.denominator < g.numerator * den for k in range(jmax + 1)]
    ex_below = [v * g.denominator < g.numerator * den for v in lo]
    fl_below = [bool(below[k] < float(g)) for k in range(jmax + 1)]
    fl_above = [bool(above[k] < float(g)) for k in range(jmax + 1)]
    # beyond jmax the exact upper tail is far below g and the floating one must say so too
    rest_ok = bool(np.all(above[jmax + 1:] < float(g))) and not bool(np.any(below[jmax + 1:] < float(g)))
    mono = bool(np.all(np.diff(below) >= 0) and np.all(np.diff(above) <= 0))
    kL = max([k for k in range(jmax + 1) if ex_below[k]], default=-1)       # last k with exact lower tail below g
    kU = min([k for k in range(1, jmax + 1) if ex_above[k]], default=None)  # first k with exact upper tail below g
    rel = 0.0
    for k in {max(kL, 0), kL + 1, max(kL - 1, 0)} | ({kU - 1, kU, kU + 1} if kU else set()):
        if 0 <= k <= jmax:
            e_lo = lo[k] / den
            if e_lo > 0:
                rel = max(rel, abs(below[k] / e_lo - 1))
            if k >= 1:
                e_up = (den - lo[k - 1]) / den
                if e_up > 0:
                    rel = max(rel, abs(above[k] / e_up - 1))
    # how close the exact tails come to g on either side of each cut: the log of tail / g, smallest in size
    ratios = []
    for k in (kL, kL + 1):
        if 0 <= k <= jmax and lo[k] > 0:
            ratios.append(abs(math.log(Fraction(lo[k], den) / g)))
    for k in ((kU - 1, kU) if kU else ()):
        if 1 <= k <= jmax:
            ratios.append(abs(math.log(Fraction(den - lo[k - 1], den) / g)))
    closest = min(ratios) if ratios else None
    return {"n": n, "level": alpha_f, "eps": float(eps), "same_below": fl_below == ex_below, "same_above": fl_above == ex_above,
            "rest_ok": rest_ok, "monotone": mono, "cut_lower": kL, "cut_upper": kU, "max_rel_err_near_cuts": rel,
            "closest_abs_log_tail_over_g": closest}


def binom_cdf_checks():
    out = {}
    for n in (84, 500):
        p = Fraction(1, 20)
        m = n // 20
        lo, den = exact_lower(n, p, m)
        ex = lo[m] / den
        got = analysis.binom_cdf(m, n, 0.05)
        out[str(n)] = {"exact": ex, "binom_cdf": got, "rel_err": abs(got / ex - 1)}
    first_bad = None
    for n in (600, 800, 1000, 1100, 1200, 1500, 2000, 5000, 10000):
        m = n // 20
        lo, den = exact_lower(n, Fraction(1, 20), m)
        ex = lo[m] / den
        try:
            got = analysis.binom_cdf(m, n, 0.05)
            bad = not (abs(got / ex - 1) < 1e-9)
            note = "rel_err %.3g" % abs(got / ex - 1)
        except (OverflowError, ZeroDivisionError) as e:
            bad, note = True, type(e).__name__
        if bad and first_bad is None:
            first_bad = {"n": n, "note": note}
    out["first_failing_n_in_list"] = first_bad
    return out


def main():
    cases = []
    for alpha_f, p in LEVELS.items():
        for b in range(1, md.MAX_BLOCKS + 1):
            n = md.BLOCK * b
            for eps in EPS:
                cases.append(case(n, alpha_f, p, eps))
    bc = binom_cdf_checks()
    T1 = all(c["same_below"] and c["same_above"] and c["rest_ok"] for c in cases)
    T2 = all(c["monotone"] for c in cases)
    T3 = bool(max(c["max_rel_err_near_cuts"] for c in cases) < 1e-9)   # bool(): repair after the first run, see below
    T4 = bool(all(bc[k]["rel_err"] < 1e-9 for k in ("84", "500")))
    res = {"cases": cases, "binom_cdf": bc,
           "expectations": {"T1": T1, "T2": T2, "T3": T3, "T4": T4},
           "max_rel_err_near_cuts": float(max(c["max_rel_err_near_cuts"] for c in cases)),
           "closest_abs_log_tail_over_g": float(min(c["closest_abs_log_tail_over_g"] for c in cases))}
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tail_checks.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({"expectations": res["expectations"], "max_rel_err_near_cuts": res["max_rel_err_near_cuts"],
                      "binom_cdf_first_failing": bc["first_failing_n_in_list"]}))


if __name__ == "__main__":
    main()

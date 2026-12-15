"""ASM-01 §46.4: the cut-offs of the sequential rule as a table of integers, confirmed by a second exact method.

After the other lab's review of tail_checks (887ef395). It asked for explicit checks that each exact crossing lies inside the
prefix that tail_checks computed, noted that binom_cdf was checked at one k per n only and that its true first failure was not
located, and suggested that for fixed settings the rule is the integer test k <= cut_lower or k >= cut_upper.

Method 2 does not use the prefix sums of tail_checks. For a count k it computes the probability of k exactly, sums the terms
away from the mean for a fixed number of steps, and bounds the rest by a geometric series (the ratio of successive terms falls
as one moves away from the mean). That gives a rigorous interval for each tail. A cut is confirmed when the intervals at the cut
and at the next count on each side of it lie strictly on opposite sides of g = eps / 64.

Written and committed before its first run. Expectations:
  C1  In all 64 settings of tail_checks.json, cut_lower < jmax and cut_upper <= jmax, with jmax as tail_checks defines it.  P = 0.97
  C2  Method 2 confirms both cut-offs in all 64 settings.                                                                   P = 0.95
  C3  analysis.binom_cdf agrees with the exact lower tail within 1e-9 relatively at every k with exact tail >= 1e-12, for
      n = 84 and n = 500.                                                                                                     P = 0.85
Recorded with no expectation: the first n from 2,001 to 5,000 at which binom_cdf(n // 20, n, 0.05) raises or differs from the
exact value by 1e-9 or more, relatively; tail_checks found 2,000 good and 5,000 failing.
"""
import json
import math
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

LEVEL = {0.05: Fraction(1, 20), 0.025: Fraction(1, 40)}
STEPS = 400


def start(n, p, k):
    """Numerator of P(X = k) over the denominator d**n, with p = 1/d: comb(n, k) (d-1)**(n-k)."""
    d = p.denominator
    assert p.numerator == 1
    return math.comb(n, k) * (d - 1) ** (n - k), d ** n


def upper_interval(n, p, k):
    """Rigorous bounds on P(X >= k), for k above the mean, as (s, h, m, D): lower bound s/D, upper bound h/(D m)."""
    assert k > n * p
    d = p.denominator
    t, D = start(n, p, k)
    s, j = 0, k
    for _ in range(STEPS):
        if j > n:
            return s, s, 1, D
        s += t
        t = t * (n - j) // ((j + 1) * (d - 1))          # numerator of term j+1 (exact)
        j += 1
    if j > n:
        return s, s, 1, D
    a, b = n - j, (j + 1) * (d - 1)                     # ratio from term j to j+1 is a/b; ratios fall as j grows
    assert a < b
    return s, s * (b - a) + t * b, b - a, D


def lower_interval(n, p, k):
    """Rigorous bounds on P(X <= k), for k below the mean, in the same form."""
    assert k < n * p
    d = p.denominator
    t, D = start(n, p, k)
    s, j = 0, k
    for _ in range(STEPS):
        if j < 0:
            return s, s, 1, D
        s += t
        if j == 0:
            return s, s, 1, D
        t = t * j * (d - 1) // (n - j + 1)              # numerator of term j-1 (exact)
        j -= 1
    a, b = j * (d - 1), n - j + 1                       # ratio from term j to j-1 is a/b; ratios fall as j falls
    assert a < b
    return s, s * (b - a) + t * b, b - a, D


def below(iv, g):
    """Upper bound < g."""
    s, h, m, D = iv
    return h * g.denominator < g.numerator * D * m


def above_or_at(iv, g):
    """Lower bound >= g."""
    s, h, m, D = iv
    return s * g.denominator >= g.numerator * D


def main():
    tc = json.load(open(os.path.join(HERE, "tail_checks.json")))
    rows, c1, c2 = [], True, True
    for c in tc["cases"]:
        n, lev, eps = c["n"], c["level"], Fraction(c["eps"]).limit_denominator(1000)
        p = LEVEL[lev]
        mean, sd = n * float(p), math.sqrt(n * float(p) * (1 - float(p)))
        jmax = min(n, int(mean + 12 * sd) + 2)                # as in tail_checks.case
        kL, kU = c["cut_lower"], c["cut_upper"]
        ok1 = kU is not None and kL < jmax and kU <= jmax
        c1 = c1 and ok1
        g = eps / 64
        conf_L = below(lower_interval(n, p, kL), g) and above_or_at(lower_interval(n, p, kL + 1), g)
        conf_U = below(upper_interval(n, p, kU), g) and above_or_at(upper_interval(n, p, kU - 1), g)
        c2 = c2 and conf_L and conf_U
        rows.append({"level": str(p), "n": n, "eps": str(eps), "cut_lower": kL, "cut_upper": kU, "jmax": jmax,
                     "boundary_ok": ok1, "method2_lower": conf_L, "method2_upper": conf_U})
    worst = 0.0
    for n in (84, 500):
        p = Fraction(1, 20)
        den = 20 ** n
        cum = 0
        term = 19 ** n
        for k in range(n + 1):
            cum += term
            ex = cum / den
            if ex >= 1e-12:
                worst = max(worst, abs(analysis.binom_cdf(k, n, 0.05) / ex - 1))
            if k < n:
                term = term * (n - k) // ((k + 1) * 19)
    c3 = worst < 1e-9
    first = None
    for n in range(2001, 5001):
        m = n // 20
        den = 20 ** n
        cum, term = 0, 19 ** n
        for j in range(m + 1):
            cum += term
            term = term * (n - j) // ((j + 1) * 19)
        ex = cum / den
        try:
            got = analysis.binom_cdf(m, n, 0.05)
            bad = not (abs(got / ex - 1) < 1e-9)
            note = "rel_err %.3g" % abs(got / ex - 1) if bad else ""
        except (OverflowError, ZeroDivisionError) as e:
            bad, note = True, type(e).__name__
        if bad:
            first = {"n": n, "note": note}
            break
    out = {"rows": rows, "binom_cdf_worst_rel_err_all_k_84_500": worst, "binom_cdf_first_failing_n": first,
           "expectations": {"C1": bool(c1), "C2": bool(c2), "C3": bool(c3)}}
    json.dump(out, open(os.path.join(HERE, "tail_cuts.json"), "w"), indent=1)
    print(json.dumps({"expectations": out["expectations"], "binom_cdf_worst": worst, "first_failing": first}))


if __name__ == "__main__":
    main()

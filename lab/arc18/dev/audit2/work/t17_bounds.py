"""exact two-sided 95% bounds (Clopper-Pearson, by bisection) for the adoption counts of t05_null.py and t06_control.py"""
from math import comb


def cdf(k, n, p):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def bounds(x, n):
    lo, hi = 0.0, 1.0
    for _ in range(60):  # upper: P(X <= x | p) = 0.025
        m = (lo + hi) / 2; lo, hi = (m, hi) if cdf(x, n, m) > 0.025 else (lo, m)
    up = lo; lo, hi = 0.0, 1.0
    for _ in range(60):  # lower: P(X >= x | p) = 0.025
        m = (lo + hi) / 2; lo, hi = (lo, m) if (1 - cdf(x - 1, n, m) if x else 0.0) > 0.025 else (m, hi)
    return (0.0 if x == 0 else lo), up


for lab, x, n in (("null fleets, 10 subjects", 2, 120), ("null fleets, 20 subjects", 0, 80), ("null fleets, 50 subjects", 0, 24), ("null fleets, all", 2, 224), ("control, Grunfeld (10 subjects)", 2, 30), ("control, Grunfeld, without the optimum artefact", 1, 30), ("control, Gasoline (18 subjects)", 0, 11), ("control, both", 2, 41)):
    a, b = bounds(x, n); print(f"{lab}: {x} of {n} = {100 * x / n:.1f}%, 95% bounds {100 * a:.1f}% to {100 * b:.1f}%")

#!/usr/bin/env python3
"""ASM-01 design check 4b: what counts of repeated misses can say about the
next draw, with the error of saying it, on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. Every number is made up.

Why this exists
  recapture_sim.py, part B, printed the average of two expressions in the
  observed counts and called them bounds on the next draw. The other lab
  showed that they are not. The inequalities hold between EXPECTED counts.
  With observed counts in their place they are plug-in estimates and can miss
  on either side: 84 units each found with chance 0.01 per draw are all
  missed twice with probability 0.99^168 = 0.185, the upper expression is
  then zero, and the expected number of new finds is 0.82. That script also
  set up counters named inside, below and above and never updated them, so
  it measured no coverage. This script measures it.

Repeat model (assumed throughout, and it is an assumption)
  Unit u has a fixed chance p_u per draw for this reader. Draws on a unit
  are independent. Units are independent. Nothing is assumed about how the
  p_u are distributed.

Quantities, for k draws already taken
  h0, h1, h2   units found in none, exactly one, exactly two of the k draws
  T            expected number of new finds on draw k+1, before any data:
               sum of p_u (1 - p_u)^k
  T_cond       the same given which units were in fact never found:
               sum of p_u over never-found units
  Between expectations (Cauchy-Schwarz; a = E h1, e = E h2, z = E h0):
      (k-1) a^2 / ( k ((k-1) a + 2 e) )   <=   T   <=   z a / (k z + a)  <=  a / k

Three ways of using the counts
  plug-in     the two outer expressions with h0, h1, h2 in place of z, a, e.
              An estimate of a bracket. No guarantee.
  limits      a confidence version. h1 and h2 are sums of independent 0/1
              variables, for which the exact Poisson limits are cautious.
              Upper limit for T: U(h1, alpha) / k.  Lower limit for T: the
              lower expression at a = L(h1, alpha/2), e = U(h2, alpha/2).
              U and L are the exact one-sided Poisson limits for a count.
  The script reports, for each world and k, how often T and T_cond fall
  below, inside and above each.

Usage: recapture_sim2.py [n=84] [reps=4000] [alpha=0.05] [seed=20261213]
"""
import json
import math
import sys

import numpy as np

from recapture_sim import WORLDS, gen

KS = (2, 3, 5, 10)
EXTRA = {
    "every unit at 0.01 (the other lab's example)": 0.01,
    "every unit at 0.05": 0.05,
}


def pois_cdf(x, mu):
    if x < 0:
        return 0.0
    t = s = math.exp(-mu)
    for j in range(1, x + 1):
        t *= mu / j
        s += t
    return min(s, 1.0)


def pois_upper(x, alpha):
    """Largest mu with P(Poisson(mu) <= x) >= alpha."""
    a, b = float(x), float(x) + 10 * math.sqrt(x + 1) + 20
    for _ in range(70):
        mid = (a + b) / 2
        if pois_cdf(x, mid) > alpha:
            a = mid
        else:
            b = mid
    return b


def pois_lower(x, alpha):
    """Smallest mu with P(Poisson(mu) >= x) >= alpha; 0 for x = 0."""
    if x == 0:
        return 0.0
    a, b = 0.0, float(x)
    for _ in range(70):
        mid = (a + b) / 2
        if 1 - pois_cdf(x - 1, mid) < alpha:
            a = mid
        else:
            b = mid
    return a


def lower_expr(k, a, e):
    return (k - 1) * a * a / (k * ((k - 1) * a + 2 * e)) if a > 0 else 0.0


def upper_expr(k, z, a):
    return z * a / (k * z + a) if z > 0 and a > 0 else 0.0


def draws(rng, n, world, kmax):
    """Per-unit chances for one frontier-class reader, and kmax + 1 draws."""
    if isinstance(world, float):
        p = np.full(n, world)
    else:
        p = gen(rng, n, world)[0][0]
    return p, rng.random((kmax + 1, n)) < p[None, :]


def main():
    a = sys.argv[1:]
    n = int(a[0]) if len(a) > 0 else 84
    reps = int(a[1]) if len(a) > 1 else 4000
    alpha = float(a[2]) if len(a) > 2 else 0.05
    seed = int(a[3]) if len(a) > 3 else 20261213
    rng = np.random.default_rng(seed)
    PU = {x: pois_upper(x, alpha) for x in range(n + 1)}
    PU2 = {x: pois_upper(x, alpha / 2) for x in range(n + 1)}
    PL2 = {x: pois_lower(x, alpha / 2) for x in range(n + 1)}
    out = {}
    worlds = dict(WORLDS)
    worlds.update(EXTRA)
    for name, world in worlds.items():
        res = {}
        print(f"\n== {name} ==  ({n} units, {reps} repetitions)")
        for k in KS:
            c = dict(T=0.0, Tc=0.0, new=0.0, lo=0.0, hi=0.0, L=0.0, U=0.0, all_missed=0,
                     plug_T_below=0, plug_T_above=0, plug_Tc_below=0, plug_Tc_above=0,
                     lim_T_below=0, lim_T_above=0, lim_Tc_below=0, lim_Tc_above=0)
            for _ in range(reps):
                p, X = draws(rng, n, world, k)
                cnt = X[:k].sum(axis=0)
                h0, h1, h2 = int((cnt == 0).sum()), int((cnt == 1).sum()), int((cnt == 2).sum())
                T = float((p * (1 - p) ** k).sum())
                Tc = float(p[cnt == 0].sum())
                lo, hi = lower_expr(k, h1, h2), upper_expr(k, h0, h1)
                L, U = lower_expr(k, PL2[h1], PU2[h2]), PU[h1] / k
                c["T"] += T; c["Tc"] += Tc; c["new"] += int((X[k] & (cnt == 0)).sum())
                c["lo"] += lo; c["hi"] += hi; c["L"] += L; c["U"] += U
                c["all_missed"] += h0 == n
                e = 1e-12
                c["plug_T_below"] += T < lo - e; c["plug_T_above"] += T > hi + e
                c["plug_Tc_below"] += Tc < lo - e; c["plug_Tc_above"] += Tc > hi + e
                c["lim_T_below"] += T < L - e; c["lim_T_above"] += T > U + e
                c["lim_Tc_below"] += Tc < L - e; c["lim_Tc_above"] += Tc > U + e
            r = {key: round(v / reps, 4) for key, v in c.items()}
            res[f"k={k}"] = r
            print(f"  k={k:2d}: expected new finds {r['T']:.2f} (given the misses {r['Tc']:.2f}; drawn {r['new']:.2f}); "
                  f"all units missed in {r['all_missed']:.3f} of runs")
            print(f"        plug-in {r['lo']:.2f} to {r['hi']:.2f}: truth below {r['plug_T_below']:.3f}, "
                  f"above {r['plug_T_above']:.3f}  (given the misses: {r['plug_Tc_below']:.3f}, {r['plug_Tc_above']:.3f})")
            print(f"        limits  {r['L']:.2f} to {r['U']:.2f}: truth below {r['lim_T_below']:.3f}, "
                  f"above {r['lim_T_above']:.3f}  (given the misses: {r['lim_Tc_below']:.3f}, {r['lim_Tc_above']:.3f})")
        out[name] = res
    json.dump(dict(n=n, reps=reps, alpha=alpha, seed=seed, results=out),
              open(f"recapture_sim2_n{n}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

"""ASM-01, section 7.1: limits with a proof behind them, beside the
Poisson candidate. Synthetic; no benchmark, unit or reader is involved.

Why this exists. recapture_sim2.py put exact Poisson limits on the
counts h1 and h2. Those counts are sums of independent 0/1 variables
with unequal chances, not Poisson variables, and the caution of the
Poisson limits for such sums was checked on a finite set of cases
(limit_checks.py) and not proved. The other lab supplied a baseline
that is proved, by inverting the Chernoff bound.

The baseline. Let S be a sum of independent 0/1 variables with
chances p_i and mean mu. Since 1 + u <= exp(u),
    E exp(t S) = prod(1 + p_i (exp(t) - 1)) <= exp(mu (exp(t) - 1))
for every real t. Markov's inequality at t = log(s / mu) then gives
    P(S >= s) <= exp(-D(s, mu))  for s > mu,
    P(S <= s) <= exp(-D(s, mu))  for s < mu,
with D(s, mu) = mu - s + s log(s / mu), and D(0, mu) = mu. Inverting:
for an observed count s, the upper limit U(s) is the mu above s with
D(s, mu) = log(1 / alpha), and the lower limit L(s) is the mu below s
with the same property (L(0) = 0, U(0) = log(1 / alpha)). Each misses
with probability at most alpha, whatever the chances are. This is
textbook material and nothing here is new mathematics.

Use in 7.1, under the repeat model (a fixed chance per unit,
independent draws, independent units), for T, the expected number of
never-found units that one further draw finds, reckoned before the
draws:
    T <= U(h1, alpha) / k
    T >= lower expression at a = L(h1, alpha / 2), e = U(h2, alpha / 2)
The second uses a union bound, so h1 and h2 need not be independent of
each other. Neither is a limit on T_cond, the expected yield given
which units were missed, nor on the number a further draw will in fact
find; both are reported for reference only.

Part A is exact: the chance that each Chernoff limit misses the mean,
over the same vectors of chances that limit_checks.py used.
Part B is a simulation on the same draws as recapture_sim2.py, so the
Poisson figures must reproduce that script's output; the script checks
that they do when run with the default arguments.

Usage: recapture_sim3.py [n=84] [reps=4000] [alpha=0.05] [seed=20261213]
       alpha is the error allowed to each end.
"""
import json
import math
import os
import random
import sys

import numpy as np

from limit_checks import families, pb_pmf
from recapture_sim import WORLDS
from recapture_sim2 import EXTRA, KS, draws, lower_expr, pois_lower, pois_upper


def dist(s, mu):
    return mu - s + (s * math.log(s / mu) if s > 0 else 0.0)


def ch_upper(s, alpha, cap):
    c = math.log(1 / alpha)
    if s == 0:
        return min(c, cap)
    a, b = float(s), float(s) + 10 * math.sqrt(s + 1) + 50
    assert dist(s, b) > c
    for _ in range(100):
        mid = (a + b) / 2
        if dist(s, mid) < c:
            a = mid
        else:
            b = mid
    return min(b, cap)


def ch_lower(s, alpha):
    if s == 0:
        return 0.0
    c = math.log(1 / alpha)
    a, b = 0.0, float(s)
    for _ in range(100):
        mid = (a + b) / 2
        if mid > 0 and dist(s, mid) < c:
            b = mid
        else:
            a = mid
    return a


def part_a(n):
    rng = random.Random(20261213)
    fams = families(rng)
    out = {}
    for alpha in (0.05, 0.025):
        up = [ch_upper(x, alpha, n) for x in range(n + 1)]
        lo = [ch_lower(x, alpha) for x in range(n + 1)]
        worst_up = worst_lo = 0.0
        for _, r in fams:
            f = pb_pmf(r)
            mu = sum(r)
            worst_up = max(worst_up, sum(v for x, v in enumerate(f) if up[x] < mu))
            worst_lo = max(worst_lo, sum(v for x, v in enumerate(f) if lo[x] > mu))
        out[str(alpha)] = dict(worst_miss_above=worst_up, worst_miss_below=worst_lo)
        print(f"A. Chernoff limits, nominal {alpha}: worst exact miss above {worst_up:.4f}, below {worst_lo:.4f}"
              f"  ({len(fams)} vectors of chances, {n} units)")
        assert worst_up <= alpha and worst_lo <= alpha
    return dict(vectors=len(fams), units=n, worst=out)


def part_b(n, reps, alpha, seed):
    rng = np.random.default_rng(seed)
    lim = dict(
        chernoff=dict(U=[ch_upper(x, alpha, n) for x in range(n + 1)],
                      U2=[ch_upper(x, alpha / 2, n) for x in range(n + 1)],
                      L2=[ch_lower(x, alpha / 2) for x in range(n + 1)]),
        poisson=dict(U=[pois_upper(x, alpha) for x in range(n + 1)],
                     U2=[pois_upper(x, alpha / 2) for x in range(n + 1)],
                     L2=[pois_lower(x, alpha / 2) for x in range(n + 1)]))
    out = {}
    worlds = dict(WORLDS)
    worlds.update(EXTRA)
    for name, world in worlds.items():
        res = {}
        print(f"\n== {name} ==  ({n} units, {reps} repetitions, {alpha} to each end)")
        for k in KS:
            c = dict(T=0.0, Tc=0.0, new=0.0)
            for m in lim:
                c.update({f"{m}_L": 0.0, f"{m}_U": 0.0, f"{m}_T_below": 0, f"{m}_T_above": 0,
                          f"{m}_Tc_below": 0, f"{m}_Tc_above": 0, f"{m}_new_below": 0, f"{m}_new_above": 0})
            for _ in range(reps):
                p, X = draws(rng, n, world, k)
                cnt = X[:k].sum(axis=0)
                h1, h2 = int((cnt == 1).sum()), int((cnt == 2).sum())
                T = float((p * (1 - p) ** k).sum())
                Tc = float(p[cnt == 0].sum())
                new = int((X[k] & (cnt == 0)).sum())
                c["T"] += T; c["Tc"] += Tc; c["new"] += new
                e = 1e-12
                for m, t in lim.items():
                    L, U = lower_expr(k, t["L2"][h1], t["U2"][h2]), t["U"][h1] / k
                    c[f"{m}_L"] += L; c[f"{m}_U"] += U
                    c[f"{m}_T_below"] += T < L - e; c[f"{m}_T_above"] += T > U + e
                    c[f"{m}_Tc_below"] += Tc < L - e; c[f"{m}_Tc_above"] += Tc > U + e
                    c[f"{m}_new_below"] += new < L - e; c[f"{m}_new_above"] += new > U + e
            r = {key: round(v / reps, 4) for key, v in c.items()}
            res[f"k={k}"] = r
            print(f"  k={k:2d}: expected new finds {r['T']:.2f}")
            for m in lim:
                print(f"        {m:8s} {r[m + '_L']:.2f} to {r[m + '_U']:.2f}: truth below {r[m + '_T_below']:.4f},"
                      f" above {r[m + '_T_above']:.4f}   (given the misses: {r[m + '_Tc_below']:.3f},"
                      f" {r[m + '_Tc_above']:.3f}; the count drawn: {r[m + '_new_below']:.3f}, {r[m + '_new_above']:.3f})")
        out[name] = res
    return out


def same_as_sim2(n, reps, alpha, seed, out):
    path = f"recapture_sim2_n{n}.json"
    if not os.path.exists(path):
        return None
    old = json.load(open(path))
    if (old["n"], old["reps"], old["alpha"], old["seed"]) != (n, reps, alpha, seed):
        return None
    for w, v in old["results"].items():
        for k, c in v.items():
            r = out[w][k]
            pairs = (("L", "poisson_L"), ("U", "poisson_U"), ("lim_T_below", "poisson_T_below"),
                     ("lim_T_above", "poisson_T_above"), ("lim_Tc_above", "poisson_Tc_above"), ("T", "T"))
            if any(abs(c[a] - r[b]) > 1e-9 for a, b in pairs):
                return False
    return True


def main():
    a = sys.argv[1:]
    n = int(a[0]) if len(a) > 0 else 84
    reps = int(a[1]) if len(a) > 1 else 4000
    alpha = float(a[2]) if len(a) > 2 else 0.05
    seed = int(a[3]) if len(a) > 3 else 20261213
    exact = part_a(n)
    out = part_b(n, reps, alpha, seed)
    same = same_as_sim2(n, reps, alpha, seed, out)
    print(f"\nPoisson figures identical to recapture_sim2's saved output: {same}")
    cells = [c for w in out.values() for c in w.values()]
    summary = {}
    for m in ("chernoff", "poisson"):
        summary[m] = dict(max_T_below=max(c[f"{m}_T_below"] for c in cells),
                          max_T_above=max(c[f"{m}_T_above"] for c in cells),
                          max_Tc_above=max(c[f"{m}_Tc_above"] for c in cells),
                          max_new_above=max(c[f"{m}_new_above"] for c in cells))
        print(f"{m}: worst miss for T below {summary[m]['max_T_below']:.4f}, above {summary[m]['max_T_above']:.4f};"
              f" for the yield given the misses, above {summary[m]['max_Tc_above']:.4f};"
              f" for the count drawn, above {summary[m]['max_new_above']:.4f}")
    wide = [c["chernoff_U"] / c["poisson_U"] for c in cells if c["poisson_U"] > 0]
    summary["upper_limit_ratio_chernoff_to_poisson"] = dict(least=round(min(wide), 3), greatest=round(max(wide), 3))
    print(f"upper limit, Chernoff over Poisson: {min(wide):.2f} to {max(wide):.2f}")
    tag = "" if alpha == 0.05 else f"_a{str(alpha).replace('0.', '')}"
    json.dump(dict(n=n, reps=reps, alpha_each_end=alpha, seed=seed, exact=exact, results=out, summary=summary,
                   poisson_identical_to_recapture_sim2=same),
              open(f"recapture_sim3_n{n}{tag}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

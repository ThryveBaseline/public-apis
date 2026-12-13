"""ASM-01, exact checks behind three statements of sections 7.1 and 9.2.

Nothing here is sampled. Every figure is an exact probability,
computed from the distribution in question. No benchmark, unit or
reader is involved.

A. Poisson limits on a sum of independent 0/1 variables.
   Section 7.1 puts exact Poisson limits on the counts h1 and h2.
   Each count is a sum of independent 0/1 variables with unequal
   chances, which is not a Poisson variable. The check computes, for
   many vectors of chances, the exact chance that the Poisson upper
   limit falls below the true mean and that the lower limit falls
   above it.

B. A binomial bound used on a draw without replacement.
   Section 9.2 bounds a share from m differing units of n. The units
   are a seeded draw without replacement from a finite pool, so the
   count is hypergeometric and not binomial. The check computes the
   exact chance that the binomial upper bound falls below the pool's
   true share, over pool sizes and true counts.

C. The anchor of the bound for nearly constant scores.
   If a value is held by at most half the pool, the chance that
   fewer than five of 60 sampled units differ from it, under a draw
   without replacement, set beside the binomial figure.

D. Two worked examples from the other lab's fourth review.
   The chance that 84 units at 0.01 are all missed twice, with the
   expected number of new finds on a third draw, given that and
   before the draws. And the other lab's two sets of five runs, with
   the same histogram and the same run totals, that give different
   answers for a fixed pair of runs, with the pooled figure that the
   histogram does determine.

Usage: limit_checks.py            writes limit_checks.json
"""
import itertools
import json
import math
import random

N_UNITS = 84
ALPHAS = (0.05, 0.025)


def pois_cdf(x, mu):
    if x < 0:
        return 0.0
    t = math.exp(-mu)
    s = t
    for i in range(1, x + 1):
        t *= mu / i
        s += t
    return min(1.0, s)


def pois_upper(x, alpha):
    lo, hi = 0.0, x + 50.0 + 10.0 * math.sqrt(x + 1.0)
    for _ in range(200):
        mid = (lo + hi) / 2
        if pois_cdf(x, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def pois_lower(x, alpha):
    if x == 0:
        return 0.0
    lo, hi = 0.0, float(x)
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1.0 - pois_cdf(x - 1, mid) < alpha:
            lo = mid
        else:
            hi = mid
    return lo


def pb_pmf(r):
    """Exact distribution of a sum of independent 0/1 variables."""
    f = [1.0]
    for p in r:
        g = [0.0] * (len(f) + 1)
        for i, v in enumerate(f):
            g[i] += v * (1 - p)
            g[i + 1] += v * p
        f = g
    return f


def families(rng):
    out = []
    for p in (0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.98):
        out.append(("all alike", [p] * N_UNITS))
    for a, b, share in itertools.product((0.0, 0.005, 0.02, 0.1), (0.2, 0.5, 0.9, 1.0), (0.05, 0.25, 0.5, 0.75)):
        k = round(N_UNITS * share)
        out.append(("two kinds", [b] * k + [a] * (N_UNITS - k)))
    for _ in range(1500):
        a, b = rng.choice(((0.3, 3), (0.5, 0.5), (1, 1), (1, 8), (2, 2), (5, 1), (0.2, 0.2)))
        out.append(("random", [rng.betavariate(a, b) for _ in range(N_UNITS)]))
    for _ in range(500):
        k = rng.randrange(1, 12)
        out.append(("a few likely, the rest rare",
                    [rng.uniform(0.6, 1.0) for _ in range(k)] + [rng.uniform(0, 0.03) for _ in range(N_UNITS - k)]))
    return out


def check_a(rng):
    ups = {a: [pois_upper(x, a) for x in range(N_UNITS + 1)] for a in ALPHAS}
    los = {a: [pois_lower(x, a) for x in range(N_UNITS + 1)] for a in ALPHAS}
    worst = {a: dict(upper=(0.0, None), lower=(0.0, None)) for a in ALPHAS}
    fams = families(rng)
    for name, r in fams:
        f = pb_pmf(r)
        mu = sum(r)
        for a in ALPHAS:
            mu_up = sum(v for x, v in enumerate(f) if ups[a][x] < mu)
            mu_lo = sum(v for x, v in enumerate(f) if los[a][x] > mu)
            if mu_up > worst[a]["upper"][0]:
                worst[a]["upper"] = (mu_up, name, round(mu, 4))
            if mu_lo > worst[a]["lower"][0]:
                worst[a]["lower"] = (mu_lo, name, round(mu, 4))
    return dict(vectors=len(fams), units=N_UNITS,
                worst={str(a): worst[a] for a in ALPHAS})


def binom_cdf(m, n, q):
    return sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(m + 1))


def cp_upper(m, n, alpha):
    if m >= n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if binom_cdf(m, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def hyp_pmf(N, K, n):
    d = math.comb(N, n)
    return {x: math.comb(K, x) * math.comb(N - K, n - x) / d
            for x in range(max(0, n - (N - K)), min(n, K) + 1)}


def check_b():
    out = {}
    for n in (28, 42, 60, 84):
        for a in ALPHAS:
            ub = [cp_upper(m, n, a) for m in range(n + 1)]
            worst = (0.0, None, None)
            for N in sorted({n + 1, n + 5, int(1.5 * n), 2 * n, 3 * n, 5 * n, 10 * n, 30 * n}):
                for K in range(0, N + 1):
                    miss = sum(v for x, v in hyp_pmf(N, K, n).items() if ub[x] < K / N)
                    if miss > worst[0]:
                        worst = (miss, N, K)
            out[f"n={n}, alpha={a}"] = dict(worst_miss=worst[0], pool=worst[1], differing=worst[2])
    return out


def check_c():
    n = 60
    binom = binom_cdf(4, n, 0.5)
    worst = (0.0, None)
    for N in list(range(n, 400)) + [500, 1000, 3000, 10000]:
        K = N - N // 2          # units that differ from a value held by at most half
        p = sum(v for x, v in hyp_pmf(N, K, n).items() if x <= 4)
        if p > worst[0]:
            worst = (p, N)
    return dict(n=n, binomial=binom, worst_without_replacement=worst[0], at_pool=worst[1])


def pair_counts(items, a, b):
    """items: for each item, the set of runs (1 to 5) in which it was found."""
    missed = [s for s in items if a not in s and b not in s]
    later = [s for s in missed if s]
    return len(missed), len(later)


def check_d():
    ex = dict(all_missed_twice=0.99 ** (2 * N_UNITS),
              expected_new_finds_given_all_missed=N_UNITS * 0.01,
              expected_new_finds_before_the_draws=N_UNITS * 0.01 * 0.99 ** 2)
    # The other lab's example. Each set lists the runs in which one item was found.
    A = [{1, 2}, {1, 2}, {3, 4}, {3, 4}, set()]
    B = [{1, 3}, {1, 4}, {2, 3}, {2, 4}, set()]
    res = {}
    for name, items in (("A", A), ("B", B)):
        h = [0] * 6
        for s in items:
            h[len(s)] += 1
        fixed = pair_counts(items, 1, 2)
        num = den = 0
        for a, b in itertools.combinations(range(1, 6), 2):
            m, l = pair_counts(items, a, b)
            den += m
            num += l
        formula = (6 * h[1] + 3 * h[2] + h[3], 10 * h[0] + 6 * h[1] + 3 * h[2] + h[3])
        assert (num, den) == formula
        res[name] = dict(histogram=h, run_totals=[sum(r in s for s in items) for r in range(1, 6)],
                         first_two_runs=dict(missed_both=fixed[0], found_later=fixed[1]),
                         pooled_over_ten_pairs=dict(found_later=num, missed_both=den))
    assert res["A"]["histogram"] == res["B"]["histogram"]
    assert res["A"]["run_totals"] == res["B"]["run_totals"]
    assert res["A"]["first_two_runs"] != res["B"]["first_two_runs"]
    ex["same_histogram_different_fixed_pair"] = res
    return ex


def main():
    rng = random.Random(20261213)
    out = dict(A_poisson_limits_on_sums=check_a(rng),
               B_binomial_bound_without_replacement=check_b(),
               C_anchor=check_c(),
               D_examples=check_d())
    a = out["A_poisson_limits_on_sums"]
    print(f"A. {a['vectors']} vectors of chances, {a['units']} units")
    for al, w in a["worst"].items():
        print(f"   nominal {al}: worst miss above {w['upper'][0]:.4f} ({w['upper'][1]}, mean {w['upper'][2]}),"
              f" below {w['lower'][0]:.4f} ({w['lower'][1]}, mean {w['lower'][2]})")
    print("B. binomial upper bound on a draw without replacement")
    for k, v in out["B_binomial_bound_without_replacement"].items():
        print(f"   {k}: worst miss {v['worst_miss']:.4f} (pool {v['pool']}, differing {v['differing']})")
    c = out["C_anchor"]
    print(f"C. fewer than five of {c['n']} differ from a value held by at most half:"
          f" binomial {c['binomial']:.3e}, without replacement at most {c['worst_without_replacement']:.3e}"
          f" (pool {c['at_pool']})")
    d = out["D_examples"]
    print(f"D. all missed twice {d['all_missed_twice']:.4f}; expected new finds on a third draw:"
          f" {d['expected_new_finds_given_all_missed']:.2f} given that all were missed,"
          f" {d['expected_new_finds_before_the_draws']:.3f} before the draws")
    for name, v in d["same_histogram_different_fixed_pair"].items():
        print(f"   {name}: histogram {v['histogram']}, run totals {v['run_totals']},"
              f" first two runs {v['first_two_runs']}, pooled {v['pooled_over_ten_pairs']}")
    with open("limit_checks.json", "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()

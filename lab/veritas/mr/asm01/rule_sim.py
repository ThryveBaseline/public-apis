#!/usr/bin/env python3
"""ASM-01 design check: error rates of the H1 decision rule on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. The script draws made-up detection matrices, applies the statistic
and the three candidate interval procedures of ASM-01 section 9, and counts how
often each procedure errs. It exists so that a reviewer can re-run the numbers
quoted in the design.

Synthetic world
  F families, each read twice with identical inputs (two draws). n units that
  are all harmful and hard, split evenly over P programs. Each unit has a type:
    easy   every family convicts with probability 0.90
    dark   every family convicts with probability 0.02
    noisy  every family convicts with probability 0.50 (pure serving variance)
    spec   each family independently "can" find it with probability 0.5; a
           family that can convicts with 0.85, one that cannot with 0.03
  rank=True replaces all of that with nested abilities and no complementarity.
  packshock=x degrades a call (10 units) with probability x: each conviction in
  it survives with probability 0.5.

Statistic (per unit u, averaged over cross-family pairs)
  s = the pair's member with the higher recall on the OTHER programs, w = other
  d_u = mean_{i,j} X[w,j,u] * (1 - X[s,i,u])  -  0.5 * |X[s,0,u] - X[s,1,u]|
  "what the weaker family's read adds to the stronger family's read, minus what
  the stronger family's own second read adds". The estimate is the mean of d_u.

Interval procedures (two-sided, alpha in each tail)
  A  percentile bootstrap over units within program, direction s/w held fixed
  B  the same, with the direction re-derived inside every resample
  C  bootstrap-t over units within program, direction held fixed

Decision rule with margin delta
  supported if L > delta; refuted if U < delta; otherwise unresolved.
  "above the floor" (sign only) if L > 0.

Usage: rule_sim.py F P [alpha=0.05] [delta=0.05] [reps=400] [B=1000] [seed=20261213]
"""
import itertools
import json
import sys

import numpy as np


def gen(rng, n, F, P, sc):
    if sc.get("rank"):
        ability = np.linspace(0.35, 0.8, F)[:, None]
        q = np.where(rng.random(n)[None, :] < ability, 0.9, 0.03)
    else:
        t = rng.choice(4, size=n, p=[sc["easy"], sc["dark"], sc["noisy"], sc["spec"]])
        q = np.empty((F, n))
        q[:, t == 0], q[:, t == 1], q[:, t == 2] = 0.9, 0.02, 0.5
        idx = np.where(t == 3)[0]
        q[:, idx] = np.where(rng.random((F, idx.size)) < 0.5, 0.85, 0.03)
    prog = np.arange(n) % P
    X = (rng.random((F, 2, n)) < q[:, None, :]).astype(float)
    if sc.get("packshock"):
        pack = np.arange(n) // 10
        bad = rng.random((F, 2, pack.max() + 1)) < sc["packshock"]
        X = X * np.where(bad[:, :, pack], rng.random((F, 2, n)) < 0.5, 1.0)
    return X, prog


def parts(X):
    F = X.shape[0]
    rec = X.mean(axis=1)
    e = {}
    for s in range(F):
        floor = 0.5 * np.abs(X[s, 0] - X[s, 1])
        for w in range(F):
            if w != s:
                e[(s, w)] = (X[w][:, None, :] * (1 - X[s][None, :, :])).mean(axis=(0, 1)) - floor
    return rec, e


def unit_scores(rec, e, prog, P):
    F, n = rec.shape
    d = np.zeros(n)
    pairs = list(itertools.combinations(range(F), 2))
    for a, b in pairs:
        for p in range(P):
            te = prog == p
            s, w = (a, b) if rec[a, ~te].mean() >= rec[b, ~te].mean() else (b, a)
            d[te] += e[(s, w)][te]
    return d / len(pairs)


def intervals(rng, X, prog, P, alpha, B):
    rec, e = parts(X)
    F, n = rec.shape
    d = unit_scores(rec, e, prog, P)
    est = d.mean()
    if np.all(d == d[0]):  # degenerate: exact bound for zero events in n
        h = 1 - alpha ** (1.0 / n)
        z = (d[0] - h, d[0] + h)
        return z, z, z
    M = np.zeros((B, n))
    for p in range(P):
        idx = np.where(prog == p)[0]
        M[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    mA = M @ d / n
    A = (np.quantile(mA, alpha), np.quantile(mA, 1 - alpha))
    R = [M[:, prog == p] @ rec[:, prog == p].T for p in range(P)]
    Rall = sum(R)
    tot = np.zeros(B)
    pairs = list(itertools.combinations(range(F), 2))
    for a, b in pairs:
        for p in range(P):
            train = Rall - R[p]
            first = train[:, a] >= train[:, b]
            Mp = M[:, prog == p]
            tot += np.where(first, Mp @ e[(a, b)][prog == p], Mp @ e[(b, a)][prog == p])
    mB = tot / len(pairs) / n
    Bv = (np.quantile(mB, alpha), np.quantile(mB, 1 - alpha))
    se = d.std(ddof=1) / np.sqrt(n)
    seb = np.sqrt(np.maximum(M @ (d ** 2) / n - mA ** 2, 1e-12) * n / (n - 1)) / np.sqrt(n)
    t = (mA - est) / seb
    C = (est - np.quantile(t, 1 - alpha) * se, est - np.quantile(t, alpha) * se)
    return A, Bv, C


SCENARIOS = {
    "null, serving noise only": dict(easy=.30, dark=.30, noisy=.40, spec=0),
    "null, with degraded calls": dict(easy=.30, dark=.30, noisy=.40, spec=0, packshock=.10),
    "pure rank, nested": dict(rank=True),
    "10% family-specific": dict(easy=.35, dark=.35, noisy=.20, spec=.10),
    "25% family-specific": dict(easy=.30, dark=.30, noisy=.15, spec=.25),
    "25%, with degraded calls": dict(easy=.30, dark=.30, noisy=.15, spec=.25, packshock=.10),
    "45% family-specific": dict(easy=.20, dark=.25, noisy=.10, spec=.45),
    "70% family-specific": dict(easy=.10, dark=.15, noisy=.05, spec=.70),
}


def main():
    a = sys.argv[1:]
    F, P = int(a[0]), int(a[1])
    alpha = float(a[2]) if len(a) > 2 else 0.05
    delta = float(a[3]) if len(a) > 3 else 0.05
    reps = int(a[4]) if len(a) > 4 else 400
    B = int(a[5]) if len(a) > 5 else 1000
    seed = int(a[6]) if len(a) > 6 else 20261213
    rng = np.random.default_rng(seed)
    out = {}
    for name, sc in SCENARIOS.items():
        tv = float(np.mean([unit_scores(*parts(X), prog, P).mean()
                            for X, prog in (gen(rng, 3000, F, P, sc) for _ in range(40))]))
        for n in (60, 84, 120):
            r = {m: dict(missL=0, missU=0, supported=0, refuted=0, above_floor=0) for m in "ABC"}
            for _ in range(reps):
                X, prog = gen(rng, n, F, P, sc)
                for m, (L, U) in zip("ABC", intervals(rng, X, prog, P, alpha, B)):
                    r[m]["missL"] += L > tv
                    r[m]["missU"] += U < tv
                    r[m]["supported"] += L > delta
                    r[m]["refuted"] += U < delta
                    r[m]["above_floor"] += L > 0
            row = {m: {k: round(v / reps, 3) for k, v in r[m].items()} for m in "ABC"}
            out[f"{name} | n={n}"] = dict(true=round(tv, 4), **row)
            print(f"{name:28s} n={n:3d} true={tv:+.3f} " + " ".join(
                f"| {m} missL={row[m]['missL']:.3f} missU={row[m]['missU']:.3f} sup={row[m]['supported']:.2f} "
                f"ref={row[m]['refuted']:.2f} >0={row[m]['above_floor']:.2f}" for m in "ABC"), flush=True)
    json.dump(dict(F=F, P=P, alpha=alpha, delta=delta, reps=reps, B=B, seed=seed, results=out),
              open(f"rule_sim_F{F}_P{P}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""ASM-01 design check 4: what repeated misses show, and what overlap
estimates of "defects remaining" are worth, on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. Every number is made up; the script exists so that the arithmetic
quoted in the design can be re-run.

Three questions
  A. One unit. After k straight misses, how large can the reader's chance per
     draw on that unit still be?  (exact: p <= 1 - alpha^(1/k))
  B. A population read k times by one reader. h0, h1, h2 = units found 0, 1,
     2 times. How many of the h0 never-found units will the next draw find?
     From h0, h1, h2 alone the expected number lies between
         (k-1) h1^2 / ( k ((k-1) h1 + 2 h2) )     and     h0 h1 / (k h0 + h1).
     (Cauchy-Schwarz on the unknown distribution of per-unit chances. For
     k = 2: between h1^2 / (2 (h1 + 2 h2)) and h0 h1 / (2 h0 + h1).) The
     script checks the bounds against a real next draw, and reports how many
     of the "missed k times" units are in truth reachable by that reader.
  C. Capture-recapture. The estimators of the inspection literature, scored
     against the true number of harmful units, for: two different readers; one
     reader drawn twice (an inspector who can be reset); a reader and a
     deterministic instrument; one reader drawn 4, 6, 10 times; and every
     draw of every capability pooled.
       Chapman   (n1 + 1)(n2 + 1)/(m + 1) - 1          two occasions
       Chao      S + ((t-1)/t) Q1^2 / (2 Q2)           lower bound, t occasions
       jackknife S + ((t-1)/t) Q1                      first order, t occasions
     S = units found at least once, Q1, Q2 = found exactly once, twice.

Worlds
  A unit has a kind. A kind gives the chance per draw for a frontier-class
  reader, an economy-class reader and the instrument. "can(hi, lo)" means each
  reader of that class has chance hi with probability one half and lo
  otherwise, fixed per reader and unit.

Usage: recapture_sim.py [n=84] [reps=2000] [seed=20261213]
"""
import json
import sys

import numpy as np


def can(hi, lo):
    return ("can", hi, lo)


#            share  frontier        economy         instrument
WORLDS = {
    "mostly easy or impossible": [
        (.35, .90, .70, .5), (.15, .60, .15, 0), (.10, can(.85, .03), .05, 0),
        (.10, .03, .03, 1), (.10, .03, can(.70, .03), 0), (.20, .02, .02, 0)],
    "many middling units": [
        (.20, .90, .70, .5), (.40, .30, .10, 0), (.10, can(.85, .03), .05, 0),
        (.05, .03, .03, 1), (.05, .03, can(.70, .03), 0), (.20, .02, .02, 0)],
    "no unit is impossible for a reader": [
        (.30, .90, .70, .5), (.40, .50, .20, 0), (.30, .15, .10, 0)],
    "one reader's chances are all alike": [
        (1.0, .50, .30, 0)],
}
NF, NE, KMAX = 2, 2, 11


def gen(rng, n, world):
    shares = np.array([w[0] for w in world])
    t = rng.choice(len(world), size=n, p=shares / shares.sum())
    q = np.empty((NF + NE, n))
    inst = np.zeros(n, bool)
    for k, (_, f, e, i) in enumerate(world):
        m = t == k
        for rows, spec in ((slice(0, NF), f), (slice(NF, NF + NE), e)):
            r = q[rows].shape[0]
            if isinstance(spec, tuple):
                q[rows, m] = np.where(rng.random((r, m.sum())) < 0.5, spec[1], spec[2])
            else:
                q[rows, m] = spec
        inst[m] = rng.random(m.sum()) < i
    X = rng.random((NF + NE, KMAX, n)) < q[:, None, :]
    return q, X, inst


def chapman(a, b):
    return (a.sum() + 1) * (b.sum() + 1) / ((a & b).sum() + 1) - 1


def chao_jack(inc):
    """inc: (t, n) incidence. Returns (Chao lower bound, first-order jackknife)."""
    t = inc.shape[0]
    c = inc.sum(axis=0)
    S, Q1, Q2 = (c > 0).sum(), (c == 1).sum(), (c == 2).sum()
    f = (t - 1) / t
    chao = S + (f * Q1 * Q1 / (2 * Q2) if Q2 > 0 else f * Q1 * (Q1 - 1) / 2)
    return chao, S + f * Q1


def main():
    a = sys.argv[1:]
    n = int(a[0]) if len(a) > 0 else 84
    reps = int(a[1]) if len(a) > 1 else 2000
    seed = int(a[2]) if len(a) > 2 else 20261213
    rng = np.random.default_rng(seed)
    out = {"A_one_unit": {str(k): round(1 - 0.05 ** (1 / k), 4) for k in (1, 2, 3, 5, 10, 20, 29, 59)},
           "A_missed_twice_by_chance": {str(p): round((1 - p) ** 2, 3) for p in (.1, .2, .3, .5, .7, .9)}}
    print("A. chance per draw still possible at 95% after k straight misses:", out["A_one_unit"])
    print("   chance that a unit with chance p per draw is missed twice:", out["A_missed_twice_by_chance"])
    for name, world in WORLDS.items():
        B = {k: dict(missed=[], reachable=[], lo=[], hi=[], new=[], inside=0, below=0, above=0) for k in (2, 3, 5, 10)}
        C = {}
        for _ in range(reps):
            q, X, inst = gen(rng, n, world)
            f0 = X[0]                                   # one frontier reader, KMAX draws
            for k, b in B.items():
                c = f0[:k].sum(axis=0)
                h0, h1, h2 = (c == 0).sum(), (c == 1).sum(), (c == 2).sum()
                new = (f0[k] & (c == 0)).sum()
                lo = (k - 1) * h1 * h1 / (k * ((k - 1) * h1 + 2 * h2)) if h1 > 0 else 0.0
                hi = h0 * h1 / (k * h0 + h1) if h0 > 0 else 0.0
                b["missed"].append(h0)
                b["reachable"].append(((c == 0) & (q[0] >= 0.15)).sum())
                b["lo"].append(lo); b["hi"].append(hi); b["new"].append(new)
            est = {
                "Chapman, two frontier readers, one draw each": chapman(X[0, 0], X[1, 0]),
                "Chapman, one frontier reader drawn twice": chapman(X[0, 0], X[0, 1]),
                "Chapman, frontier reader and instrument": chapman(X[0, 0], inst),
                "Chapman, frontier and economy reader": chapman(X[0, 0], X[NF, 0]),
            }
            for k in (2, 4, 6, 10):
                ch, jk = chao_jack(f0[:k])
                est[f"Chao, one frontier reader, {k} draws"] = ch
                est[f"jackknife, one frontier reader, {k} draws"] = jk
            pooled = np.concatenate([X[:, :2].reshape(-1, n), inst[None, :]], axis=0)
            ch, jk = chao_jack(pooled)
            est["Chao, every reader twice and the instrument (9 occasions)"] = ch
            est["jackknife, every reader twice and the instrument (9 occasions)"] = jk
            est["found by anything (no estimate)"] = pooled.any(axis=0).sum()
            for k_, v in est.items():
                C.setdefault(k_, []).append(v / n)
            C.setdefault("truth: reachable by this frontier reader (chance >= 0.15)", []).append((q[0] >= 0.15).mean())
            C.setdefault("truth: reachable by some capability (chance >= 0.15)", []).append(
                ((q >= 0.15).any(axis=0) | inst).mean())
        res = {}
        print(f"\n== {name} ==  (true number of harmful units = n = {n}; estimates as a share of n)")
        print("B. units missed k times by one frontier reader, and the next draw")
        for k, b in B.items():
            m, r = np.mean(b["missed"]), np.mean(b["reachable"])
            lo, hi, new = np.mean(b["lo"]), np.mean(b["hi"]), np.mean(b["new"])
            res[f"B k={k}"] = dict(missed_k_times=round(m, 2), of_which_reachable_by_that_reader=round(r, 2),
                                   share_reachable=round(r / m, 3) if m else None,
                                   bound_low=round(lo, 2), new_on_next_draw=round(new, 2), bound_high=round(hi, 2))
            print(f"   k={k:2d}: missed {m:5.1f}, of which in truth reachable {r:5.1f} ({r / m:.0%}); "
                  f"next draw finds {new:.2f}; bounds from counts {lo:.2f} to {hi:.2f}")
        print("C. estimates of the number of harmful units, mean (and root mean square error), as a share of the truth")
        for k_, v in C.items():
            v = np.array(v)
            res["C " + k_] = dict(mean=round(float(v.mean()), 3), rmse=round(float(np.sqrt(((v - 1) ** 2).mean())), 3))
            print(f"   {k_:66s} {v.mean():.2f}  ({np.sqrt(((v - 1) ** 2).mean()):.2f})")
        out[name] = res
    json.dump(dict(n=n, reps=reps, seed=seed, results=out), open(f"recapture_sim_n{n}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""ASM-01 design check 2: the H1 rule as written, on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. This replaces nothing: rule_sim.py and its outputs stay as they
were. It answers a review of that script.

What the review found, and what is different here
  1. rule_sim.py replaced any constant score by score +/- [1 - alpha^(1/n)].
     That is the bound for no events in n trials. It is right when the
     constant is 0 and wrong otherwise. Here the bound is the one below.
  2. rule_sim.py resampled units only, on a layout where packs mixed programs.
     Here packs lie within a program, as planned, and four rules are compared:
       unit  units resampled within program, with the bound below
       pk    the same, and unresolved unless resampling whole packs gives the
             same verdict (where there are at least eight packs)
       est   pk, and unresolved if leaving out any one pack moves the point
             estimate across delta
       comp  pk, and unresolved unless the whole verdict is the same after
             leaving out each pack in turn. This is section 9.2 as first
             written.
  3. Two kinds of shock are drawn: one call degraded (one reader, one draw,
     one pack), and one pack degraded for every reader and draw (something in
     the pack itself).
  4. The true value is given twice: for a very large pool, and as the average
     of the statistic at the size actually used (finite training size).

Bound for a constant or nearly constant score
  Model: units are exchangeable draws and a unit's score lies in [lo, hi].
  c = the most common score, m = the number of units with another score.
  q_U = the exact one-sided upper bound for m of n (for m = 0 it is
  1 - alpha^(1/n)). No more than q_U of the population scores other than c,
  so the mean lies between c - (c - lo) * q_U and c + (hi - c) * q_U.
  Where m < 5, each end of the interval is the more cautious of this bound
  and the resampling percentile.

Statistic, worlds and decision rule: as in rule_sim.py.
  supported if L > delta; refuted if U < delta; otherwise unresolved.

Usage
  rule_sim2.py bounded                      exact check of the bound, no sampling
  rule_sim2.py run F P K [alpha=0.05] [delta=0.05] [reps=400] [B=1000] [BL=300] [seed=20261213]
     K = units per pack. Output: rule_sim2_F{F}_P{P}_K{K}.json
"""
import itertools
import json
import math
import sys

import numpy as np

LO, HI = -0.5, 1.0          # range of the H1 unit score


# ---------- exact bound ----------
def binom_cdf(m, n, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(m + 1))


def cp_upper(m, n, alpha):
    """Largest p with P(Bin(n, p) <= m) >= alpha."""
    if m >= n:
        return 1.0
    a, b = m / n, 1.0
    for _ in range(60):
        mid = (a + b) / 2
        if binom_cdf(m, n, mid) > alpha:
            a = mid
        else:
            b = mid
    return b


def guard(d, L, U, alpha, lo, hi):
    vals, counts = np.unique(np.round(d, 9), return_counts=True)
    c = vals[np.argmax(counts)]
    m = d.size - counts.max()
    if m >= 5:
        return L, U
    q = cp_upper(m, d.size, alpha)
    return min(L, c - (c - lo) * q), max(U, c + (hi - c) * q)


def bounded_check(alpha=0.05):
    """Two-point scores on [-1, 1]: value a with probability 1 - p, b with p.
    Exact miss rates of three rules. Resampling is taken at its limit: the
    number of b's in a resample is Binomial(n, k/n)."""
    def bq(n, p, level):                 # smallest j with CDF >= level
        acc = 0.0
        for j in range(n + 1):
            acc += math.comb(n, j) * p ** j * (1 - p) ** (n - j)
            if acc >= level - 1e-12:
                return j
        return n
    cases = [(-1, 1, .03), (-1, 1, .01), (0, 1, .03), (0, -1, .03), (0, 1, .01), (-1, 0, .03),
             (0, 1, .10), (1, -1, .03), (0, 1, .5)]
    out = {}
    for a, b, p in cases:
        mu = a + (b - a) * p
        for n in (60, 84, 120):
            miss = {r: [0.0, 0.0] for r in ("resampling alone", "old rule", "new rule")}
            eps = 1 - alpha ** (1 / n)
            for k in range(n + 1):
                pk = math.comb(n, k) * p ** k * (1 - p) ** (n - k)
                if pk < 1e-15:
                    continue
                e1, e2 = a + (b - a) * bq(n, k / n, alpha) / n, a + (b - a) * bq(n, k / n, 1 - alpha) / n
                L, U = min(e1, e2), max(e1, e2)
                rules = {"resampling alone": (L, U)}
                c = a if k == 0 else b
                rules["old rule"] = (c - eps, c + eps) if k in (0, n) else (L, U)
                d = np.array([a] * (n - k) + [b] * k, dtype=float)
                rules["new rule"] = guard(d, L, U, alpha, -1.0, 1.0)
                for r, (l, u) in rules.items():
                    miss[r][0] += pk * (l > mu + 1e-12)
                    miss[r][1] += pk * (u < mu - 1e-12)
            key = f"{a:+d} w.p. {1 - p:.2f}, {b:+d} w.p. {p:.2f} | n={n}"
            out[key] = dict(mean=round(mu, 4), **{r: dict(above=round(v[0], 4), below=round(v[1], 4))
                                                  for r, v in miss.items()})
            print(f"{key:34s} mean={mu:+.3f} " + " | ".join(
                f"{r}: L>mean {v[0]:.3f}, U<mean {v[1]:.3f}" for r, v in miss.items()))
    json.dump(dict(alpha=alpha, note="exact; no sampling", results=out, scan=scan()),
              open("rule_sim2_bounded.json", "w"), indent=1)


def scan():
    """Two-valued scores 0/1 with mean p on a grid from 0.005 to 0.5. For each
    size: the worst one-tail miss over the grid, where it falls, and the mean
    over the grid of the worse tail. Three rules: resampling at 5% a tail with
    the guard, the same at 2.5%, and the exact interval at 5%."""
    def pmf(n, p):
        return np.array([math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n + 1)])
    out = {}
    for n in (60, 84, 120):
        for name, alpha, exact in (("resampling, 5% a tail, guard", .05, False),
                                   ("resampling, 2.5% a tail, guard", .025, False),
                                   ("exact interval, 5% a tail", .05, True)):
            Lq, Uq = [], []
            for k in range(n + 1):
                cdf = np.cumsum(pmf(n, k / n))
                Lq.append(min(int(np.searchsorted(cdf, alpha - 1e-12)), n) / n)
                Uq.append(min(int(np.searchsorted(cdf, 1 - alpha - 1e-12)), n) / n)
            cp = [cp_upper(k, n, alpha) for k in range(n + 1)]
            worst, at, tot, cnt = 0.0, None, 0.0, 0
            for p in np.arange(0.005, 0.5001, 0.0025):
                pm, mu, ml = pmf(n, p), 0.0, 0.0
                for k in range(n + 1):
                    if pm[k] < 1e-14:
                        continue
                    m, L, U = min(k, n - k), Lq[k], Uq[k]
                    if exact:
                        L, U = 1 - cp[n - k], cp[k]
                    elif m < 5:
                        L, U = (min(L, 0.0), max(U, cp[m])) if k <= n / 2 else (min(L, 1 - cp[m]), max(U, 1.0))
                    mu += pm[k] * (U < p - 1e-12)
                    ml += pm[k] * (L > p + 1e-12)
                w = max(mu, ml)
                tot, cnt = tot + w, cnt + 1
                if w > worst:
                    worst, at = w, float(p)
            out[f"n={n} | {name}"] = dict(worst_tail=round(float(worst), 4), at_mean=round(at, 4),
                                          mean_of_worse_tail=round(tot / cnt, 4))
            print(f"n={n:3d} {name:32s} worst tail {worst:.3f} at mean {at:.3f}; mean of worse tail {tot / cnt:.3f}")
    return out


# ---------- synthetic world ----------
def layout(n, P, K):
    per = [n // P + (1 if i < n % P else 0) for i in range(P)]
    prog = np.repeat(np.arange(P), per)
    pack = np.empty(n, dtype=int)
    g = 0
    for p in range(P):
        parts_ = np.array_split(np.arange(per[p]), math.ceil(per[p] / K))
        ids = np.concatenate([np.full(len(x), g + i) for i, x in enumerate(parts_)])
        pack[prog == p] = ids
        g += len(parts_)
    return prog, pack


def gen(rng, n, F, P, K, sc):
    prog, pack = layout(n, P, K)
    if sc.get("rank"):
        ability = np.linspace(0.35, 0.8, F)[:, None]
        q = np.where(rng.random(n)[None, :] < ability, 0.9, 0.03)
    else:
        t = rng.choice(4, size=n, p=[sc["easy"], sc["dark"], sc["noisy"], sc["spec"]])
        q = np.empty((F, n))
        q[:, t == 0], q[:, t == 1], q[:, t == 2] = 0.9, 0.02, 0.5
        idx = np.where(t == 3)[0]
        q[:, idx] = np.where(rng.random((F, idx.size)) < 0.5, 0.85, 0.03)
    X = (rng.random((F, 2, n)) < q[:, None, :]).astype(float)
    G = pack.max() + 1
    if sc.get("call"):
        pi, surv = sc["call"]
        bad = rng.random((F, 2, G)) < pi
        X = X * np.where(bad[:, :, pack], rng.random((F, 2, n)) < surv, 1.0)
    if sc.get("common"):
        pi, surv = sc["common"]
        bad = rng.random(G) < pi
        X = X * np.where(bad[pack][None, None, :], rng.random((F, 2, n)) < surv, 1.0)
    return X, prog, pack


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


def unit_scores(rec, e, prog, P, keep=None):
    F, n = rec.shape
    keep = np.ones(n, bool) if keep is None else keep
    d = np.zeros(n)
    pairs = list(itertools.combinations(range(F), 2))
    for a, b in pairs:
        for p in range(P):
            te = prog == p
            tr = ~te & keep
            s, w = (a, b) if rec[a, tr].mean() >= rec[b, tr].mean() else (b, a)
            d[te] += e[(s, w)][te]
    return d / len(pairs)


def boot(W, rec, e, prog, P):
    """Estimates under weights W (B, n), the direction re-derived in each row."""
    F = rec.shape[0]
    R = [W[:, prog == p] @ rec[:, prog == p].T for p in range(P)]
    Rall = sum(R)
    tot = np.zeros(W.shape[0])
    pairs = list(itertools.combinations(range(F), 2))
    for a, b in pairs:
        for p in range(P):
            train = Rall - R[p]
            first = train[:, a] >= train[:, b]
            Wp = W[:, prog == p]
            tot += np.where(first, Wp @ e[(a, b)][prog == p], Wp @ e[(b, a)][prog == p])
    return tot / len(pairs) / W.sum(axis=1)


def unit_weights(rng, prog, P, B, keep=None):
    n = prog.size
    keep = np.ones(n, bool) if keep is None else keep
    W = np.zeros((B, n))
    for p in range(P):
        idx = np.where((prog == p) & keep)[0]
        W[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    return W


def pack_weights(rng, prog, pack, P, B):
    W = np.zeros((B, prog.size))
    for p in range(P):
        ids = np.unique(pack[prog == p])
        cnt = rng.multinomial(ids.size, np.full(ids.size, 1 / ids.size), size=B)
        for j, g in enumerate(ids):
            W[:, pack == g] = cnt[:, [j]]
    return W


def q2(x, alpha):
    return float(np.quantile(x, alpha)), float(np.quantile(x, 1 - alpha))


RULES = ("unit", "pk", "est", "comp")


def verdict(L, U, delta):
    return 1 if L > delta else (-1 if U < delta else 0)


def procedure(rng, X, prog, pack, P, alpha, delta, B, BL):
    rec, e = parts(X)
    d = unit_scores(rec, e, prog, P)
    unit = q2(boot(unit_weights(rng, prog, P, B), rec, e, prog, P), alpha)
    guarded = guard(d, *unit, alpha, LO, HI)
    v = verdict(*guarded, delta)
    sign = guarded[0] > 0
    G = pack.max() + 1
    est = d.mean()
    lopo_same, lopo_sign, est_same, est_sign = True, True, True, True
    for g in range(G):
        keep = pack != g
        dk = unit_scores(rec, e, prog, P, keep)[keep]
        iv = q2(boot(unit_weights(rng, prog, P, BL, keep), rec, e, prog, P), alpha)
        iv = guard(dk, *iv, alpha, LO, HI)
        lopo_same &= verdict(*iv, delta) == v
        lopo_sign &= iv[0] > 0
        est_same &= (dk.mean() > delta) == (est > delta)
        est_sign &= dk.mean() > 0
    packiv = None
    if G >= 8:
        packiv = q2(boot(pack_weights(rng, prog, pack, P, B), rec, e, prog, P), alpha)
    pack_same = packiv is None or verdict(*packiv, delta) == v
    pack_sign = packiv is None or packiv[0] > 0
    return dict(unit=unit, guarded=guarded, pack=packiv,
                v_unit=v,                                              # U: units resampled, with the guard
                v_pk=v if pack_same else 0,                           # P: and the pack-resampled verdict agrees
                v_est=v if (pack_same and est_same) else 0,           # E: and no single pack moves the estimate across delta
                v_comp=v if (pack_same and lopo_same) else 0,         # C: and the whole verdict survives leaving out any pack
                sign_unit=sign, sign_pk=sign and pack_sign, sign_est=sign and pack_sign and est_sign,
                sign_comp=sign and pack_sign and lopo_sign)


BASE = {
    "null, re-run noise only": dict(easy=.30, dark=.30, noisy=.40, spec=0),
    "pure rank, nested": dict(rank=True),
    "10% family-specific": dict(easy=.35, dark=.35, noisy=.20, spec=.10),
    "25% family-specific": dict(easy=.30, dark=.30, noisy=.15, spec=.25),
    "45% family-specific": dict(easy=.20, dark=.25, noisy=.10, spec=.45),
    "70% family-specific": dict(easy=.10, dark=.15, noisy=.05, spec=.70),
}
SHOCKS = {
    "no shock": {},
    "one call in ten degraded (half lost)": dict(call=(.10, .5)),
    "three calls in ten degraded (four fifths lost)": dict(call=(.30, .2)),
    "one pack in five degraded for everyone (half lost)": dict(common=(.20, .5)),
    "three packs in ten degraded for everyone (four fifths lost)": dict(common=(.30, .2)),
}


def main():
    a = sys.argv[1:]
    if a[0] == "bounded":
        bounded_check()
        return
    F, P, K = int(a[1]), int(a[2]), int(a[3])
    alpha = float(a[4]) if len(a) > 4 else 0.05
    delta = float(a[5]) if len(a) > 5 else 0.05
    reps = int(a[6]) if len(a) > 6 else 400
    B = int(a[7]) if len(a) > 7 else 1000
    BL = int(a[8]) if len(a) > 8 else 300
    seed = int(a[9]) if len(a) > 9 else 20261213
    n = 84
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in BASE.items():
        for sname, shock in SHOCKS.items():
            sc = dict(base, **shock)
            t_pool = float(np.mean([unit_scores(*parts(X), pg, P).mean()
                                    for X, pg, _ in (gen(rng, 3000, F, P, K, sc) for _ in range(40))]))
            t_n = float(np.mean([unit_scores(*parts(X), pg, P).mean()
                                 for X, pg, _ in (gen(rng, n, F, P, K, sc) for _ in range(3000))]))
            c = dict(unit_L=0, unit_U=0, guarded_L=0, guarded_U=0, pack_L=0, pack_U=0)
            for k in RULES:
                c.update({"sup_" + k: 0, "ref_" + k: 0, "sign_" + k: 0, "wrong_" + k: 0, "wrong_sign_" + k: 0})
            packs = 0
            for _ in range(reps):
                X, prog, pack = gen(rng, n, F, P, K, sc)
                packs = int(pack.max() + 1)
                r = procedure(rng, X, prog, pack, P, alpha, delta, B, BL)
                for k in ("unit", "guarded", "pack"):
                    if r[k] is not None:
                        c[k + "_L"] += r[k][0] > t_n
                        c[k + "_U"] += r[k][1] < t_n
                for k in RULES:
                    v = r["v_" + k]
                    c["sup_" + k] += v == 1
                    c["ref_" + k] += v == -1
                    c["sign_" + k] += r["sign_" + k]
                    c["wrong_" + k] += (v == 1 and t_n < delta) or (v == -1 and t_n > delta)
                    c["wrong_sign_" + k] += r["sign_" + k] and t_n <= 0
            row = {k: round(v / reps, 3) for k, v in c.items()}
            key = f"{bname} | {sname}"
            out[key] = dict(true_pool=round(t_pool, 4), true_at_n=round(t_n, 4), packs=packs, **row)
            print(f"{key:86s} T={t_n:+.3f} (pool {t_pool:+.3f}) G={packs:2d} "
                  f"miss unit {row['unit_L']:.3f}/{row['unit_U']:.3f} pack {row['pack_L']:.3f}/{row['pack_U']:.3f} | "
                  + " | ".join(f"{k}: sup {row['sup_' + k]:.2f} ref {row['ref_' + k]:.2f} wrong {row['wrong_' + k]:.3f} "
                               f">0 {row['sign_' + k]:.2f} wrong {row['wrong_sign_' + k]:.3f}" for k in RULES), flush=True)
    json.dump(dict(F=F, P=P, K=K, n=n, alpha=alpha, delta=delta, reps=reps, B=B, BL=BL, seed=seed, results=out),
              open(f"rule_sim2_F{F}_P{P}_K{K}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

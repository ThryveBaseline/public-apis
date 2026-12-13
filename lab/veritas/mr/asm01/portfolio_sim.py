#!/usr/bin/env python3
"""ASM-01 design check 3: a mixed portfolio against a frontier-only portfolio
AT THE SAME BUDGET, on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. The script draws made-up detection matrices and counts how often
the rule gives each verdict.

Why this exists
  mixed_team_sim.py compares one mixed team with every frontier read, which
  costs more. The owner asked for the comparison against strong frontier-only
  portfolios at equivalent resources. Here both sides get the same budget and
  the same selection rule; the only difference is what they may buy.

Synthetic world
  As mixed_team_sim.py: one deterministic instrument, NE economy-class readers
  and NF frontier-class readers, each reader drawn twice, six kinds of unit
  with the same conviction probabilities. Units are split evenly over P
  programs and read in packs of K within a program. With shock on, each call
  (one reader, one draw, one pack) is degraded with probability 0.10 and then
  loses each conviction with probability 0.5.

What can be bought
  the instrument (cost CD), a draw of an economy reader (cost CE), a draw of
  a frontier reader (cost 1). A portfolio is the instrument in or out and 0,
  1 or 2 draws of each reader. FRONTIER-ONLY portfolios hold frontier draws
  only. ANY portfolios hold anything.

Selection and score
  For each held-out program and each budget b, each side takes the portfolio
  of cost <= b with the highest union recall on the OTHER programs, by exact
  search over all portfolios (ties to the cheaper). A portfolio's recall is
  averaged over the ways of taking its draws.
  Statistic at budget b = recall(chosen ANY) - recall(chosen FRONTIER-ONLY)
  on the held-out programs. On the programs used for choosing it cannot be
  negative, because ANY contains FRONTIER-ONLY; held out, it can.

Interval and rule
  Units resampled within program, both choices re-derived in every resample,
  percentiles alpha and 1 - alpha, with the guard of rule_sim2.py for nearly
  constant scores (range -1 to 1). Verdicts, each given at alpha = 0.05 and at
  0.05 / 8:
    "mixed more complete"          L > delta
    "no practical difference"      -delta < L and U < delta
    "frontier-only more complete"  U < -delta
    otherwise unresolved

Usage: portfolio_sim.py P [NF=2] [NE=2] [shock=0] [K=10] [CE=0.2] [CD=0.05] [delta=0.05] [reps=400] [B=4000] [seed=20261213]
"""
import itertools
import json
import sys

import numpy as np

from rule_sim2 import guard, layout

TYPES = ["easy", "sem", "fspec", "mech", "quirk", "dark"]
BUDGETS = (1, 2, 3, 4)
ALPHAS = (0.05, 0.05 / 8)


def gen(rng, n, P, NF, NE, K, sc, shock):
    prog, pack = layout(n, P, K)
    t = rng.choice(len(TYPES), size=n, p=[sc[k] for k in TYPES])
    qf = np.empty((NF, n))
    qe = np.empty((NE, n))
    for k, (f, e) in enumerate([(.90, .70), (.60, .15), (None, .05), (.03, .03), (.03, None), (.02, .02)]):
        m = t == k
        qf[:, m] = f if f is not None else np.where(rng.random((NF, m.sum())) < 0.5, 0.85, 0.03)
        qe[:, m] = e if e is not None else np.where(rng.random((NE, m.sum())) < 0.5, 0.70, 0.03)
    inst = ((t == 0) & (rng.random(n) < 0.5)) | (t == 3)
    XF = rng.random((NF, 2, n)) < qf[:, None, :]
    XE = rng.random((NE, 2, n)) < qe[:, None, :]
    if shock:
        G = pack.max() + 1
        for X in (XF, XE):
            bad = rng.random((X.shape[0], 2, G)) < 0.10
            X &= ~(bad[:, :, pack] & (rng.random(X.shape) < 0.5))
    return inst, XE, XF, prog


def portfolios(NF, NE, CE, CD):
    cfg = [(i,) + c for i in (0, 1) for c in itertools.product((0, 1, 2), repeat=NE + NF)]
    cfg = np.array(cfg)
    cost = cfg[:, 0] * CD + cfg[:, 1:1 + NE].sum(axis=1) * CE + cfg[:, 1 + NE:].sum(axis=1) * 1.0
    fonly = (cfg[:, 0] == 0) & (cfg[:, 1:1 + NE].sum(axis=1) == 0)
    return cfg, cost, fonly


def values(cfg, inst, XE, XF):
    """V[c, u] = chance that portfolio c convicts unit u, over its draw choices."""
    readers = np.concatenate([XE, XF], axis=0).astype(float)       # (NE + NF, 2, n)
    miss1 = (1 - readers).mean(axis=1)
    miss2 = (1 - readers).prod(axis=1)
    V = np.empty((cfg.shape[0], inst.size))
    for c, row in enumerate(cfg):
        miss = 1 - inst.astype(float) if row[0] else np.ones(inst.size)
        for r, k in enumerate(row[1:]):
            if k == 1:
                miss = miss * miss1[r]
            elif k == 2:
                miss = miss * miss2[r]
        V[c] = 1 - miss
    return V


def estimate(V, cost, fonly, prog, P, W=None, want_choice=False):
    """(rows, budgets) estimates under weights W, both choices re-derived per row."""
    n = V.shape[1]
    if W is None:
        W = np.ones((1, n))
    rows = np.arange(W.shape[0])
    tot = np.zeros((W.shape[0], len(BUDGETS)))
    d = np.zeros((len(BUDGETS), n))
    chosen = {}
    for p in range(P):
        te = prog == p
        Rtr = W[:, ~te] @ V[:, ~te].T - 1e-6 * cost[None, :]
        Rte = W[:, te] @ V[:, te].T
        for j, b in enumerate(BUDGETS):
            ok = cost <= b + 1e-9
            ca = np.argmax(np.where(ok[None, :], Rtr, -np.inf), axis=1)
            cf = np.argmax(np.where((ok & fonly)[None, :], Rtr, -np.inf), axis=1)
            tot[:, j] += Rte[rows, ca] - Rte[rows, cf]
            if want_choice:
                d[j, te] = V[ca[0], te] - V[cf[0], te]
                chosen[(p, b)] = (int(ca[0]), int(cf[0]))
    est = tot / W.sum(axis=1)[:, None]
    return (est, d, chosen) if want_choice else est


def one(rng, inst, XE, XF, prog, P, cfg, cost, fonly, B):
    V = values(cfg, inst, XE, XF)
    est, d, _ = estimate(V, cost, fonly, prog, P, want_choice=True)
    W = np.zeros((B, inst.size))
    for p in range(P):
        idx = np.where(prog == p)[0]
        W[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    b = estimate(V, cost, fonly, prog, P, W)
    out = {}
    for j in range(len(BUDGETS)):
        for a in ALPHAS:
            L, U = float(np.quantile(b[:, j], a)), float(np.quantile(b[:, j], 1 - a))
            out[(j, a)] = guard(d[j], L, U, a, -1.0, 1.0)
    return est[0], out


SCENARIOS = {
    "frontier subsumes the rest": dict(easy=.30, sem=.30, fspec=.15, mech=0, quirk=0, dark=.25),
    "instrument reaches 5%": dict(easy=.30, sem=.28, fspec=.15, mech=.05, quirk=0, dark=.22),
    "instrument 10%": dict(easy=.30, sem=.25, fspec=.15, mech=.10, quirk=0, dark=.20),
    "economy quirk 10%": dict(easy=.30, sem=.25, fspec=.15, mech=0, quirk=.10, dark=.20),
    "instrument 10%, quirk 10%": dict(easy=.30, sem=.20, fspec=.10, mech=.10, quirk=.10, dark=.20),
    "instrument 15%, quirk 15%": dict(easy=.25, sem=.15, fspec=.10, mech=.15, quirk=.15, dark=.20),
    "instrument 25%, quirk 10%": dict(easy=.25, sem=.15, fspec=.05, mech=.25, quirk=.10, dark=.20),
}


def describe(cfg, c, NE):
    row = cfg[c]
    return f"instrument {'in' if row[0] else 'out'}, economy draws {int(row[1:1 + NE].sum())}, frontier draws {int(row[1 + NE:].sum())}"


def main():
    a = sys.argv[1:]
    P = int(a[0])
    NF = int(a[1]) if len(a) > 1 else 2
    NE = int(a[2]) if len(a) > 2 else 2
    shock = int(a[3]) if len(a) > 3 else 0
    K = int(a[4]) if len(a) > 4 else 10
    CE = float(a[5]) if len(a) > 5 else 0.2
    CD = float(a[6]) if len(a) > 6 else 0.05
    delta = float(a[7]) if len(a) > 7 else 0.05
    reps = int(a[8]) if len(a) > 8 else 400
    B = int(a[9]) if len(a) > 9 else 4000
    seed = int(a[10]) if len(a) > 10 else 20261213
    n = 84
    rng = np.random.default_rng(seed)
    cfg, cost, fonly = portfolios(NF, NE, CE, CD)
    out = {}
    for name, sc in SCENARIOS.items():
        big = [gen(rng, 6000, P, NF, NE, K, sc, shock) for _ in range(12)]
        pool, picks, rec_any, rec_fo = [], None, [], []
        for inst, XE, XF, pg in big:
            V = values(cfg, inst, XE, XF)
            est, _, ch = estimate(V, cost, fonly, pg, P, want_choice=True)
            pool.append(est[0])
            picks = picks or ch
            rec_any.append([V[ch[(0, b)][0], pg == 0].mean() for b in BUDGETS])
            rec_fo.append([V[ch[(0, b)][1], pg == 0].mean() for b in BUDGETS])
        t_pool = np.mean(pool, axis=0)
        t_n = np.mean([estimate(values(cfg, i, e, f), cost, fonly, pg, P)[0]
                       for i, e, f, pg in (gen(rng, n, P, NF, NE, K, sc, shock) for _ in range(1500))], axis=0)
        cnt = {(j, al): dict(missL=0, missU=0, more=0, same=0, less=0) for j in range(len(BUDGETS)) for al in ALPHAS}
        for _ in range(reps):
            inst, XE, XF, prog = gen(rng, n, P, NF, NE, K, sc, shock)
            _, iv = one(rng, inst, XE, XF, prog, P, cfg, cost, fonly, B)
            for (j, al), (L, U) in iv.items():
                c = cnt[(j, al)]
                c["missL"] += L > t_n[j]
                c["missU"] += U < t_n[j]
                c["more"] += L > delta
                c["same"] += (L > -delta) and (U < delta)
                c["less"] += U < -delta
        for j, b in enumerate(BUDGETS):
            row = dict(true_pool=round(float(t_pool[j]), 4), true_at_n=round(float(t_n[j]), 4),
                       pool_choice_any=describe(cfg, picks[(0, b)][0], NE),
                       pool_choice_frontier_only=describe(cfg, picks[(0, b)][1], NE),
                       pool_recall_any=round(float(np.mean([r[j] for r in rec_any])), 3),
                       pool_recall_frontier_only=round(float(np.mean([r[j] for r in rec_fo])), 3))
            for al, tag in zip(ALPHAS, ("unadjusted", "adjusted")):
                row[tag] = {k: round(v / reps, 3) for k, v in cnt[(j, al)].items()}
            out[f"{name} | budget {b}"] = row
            u, ad = row["unadjusted"], row["adjusted"]
            print(f"{name:28s} b={b} T={t_n[j]:+.3f} (pool {t_pool[j]:+.3f}; any {row['pool_recall_any']:.2f} [{row['pool_choice_any']}] "
                  f"vs frontier {row['pool_recall_frontier_only']:.2f}) | 5%: miss {u['missL']:.3f}/{u['missU']:.3f} more {u['more']:.2f} "
                  f"same {u['same']:.2f} less {u['less']:.2f} | 5%/7: more {ad['more']:.2f} same {ad['same']:.2f} less {ad['less']:.2f}",
                  flush=True)
    tag = f"P{P}_F{NF}_E{NE}" + ("_shock" if shock else "") + (f"_CE{CE}" if CE != 0.2 else "")
    json.dump(dict(P=P, NF=NF, NE=NE, shock=shock, K=K, CE=CE, CD=CD, n=n, delta=delta, reps=reps, B=B, seed=seed,
                   budgets=BUDGETS, results=out), open(f"portfolio_sim_{tag}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

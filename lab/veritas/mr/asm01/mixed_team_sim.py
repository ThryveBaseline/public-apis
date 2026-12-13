#!/usr/bin/env python3
"""ASM-01 design check: the mixed-team decision rule (H9) on SYNTHETIC data.

No benchmark, no program under test, no reader and no result of any study is
used here. The script draws made-up detection matrices and counts how often
the registered rule gives each verdict, so that a reviewer can re-run the
numbers quoted in the design.

Synthetic world
  One deterministic instrument (the same answer every run), NE economy-class
  readers and NF frontier-class readers, each reader drawn twice on identical
  inputs. n units, all harmful and hard, split evenly over P programs. Each
  unit has a type; the numbers are conviction probabilities per draw.
    easy   frontier 0.90, economy 0.70, instrument reaches half of them
    sem    frontier 0.60, economy 0.15, instrument never
    fspec  each frontier reader "can" with probability 0.5 (then 0.85, else
           0.03); economy 0.05; instrument never
    mech   instrument always; every reader 0.03   (dark to readers)
    quirk  each economy reader "can" with probability 0.5 (then 0.70, else
           0.03); frontier 0.03; instrument never (dark to frontier)
    dark   every reader 0.02; instrument never

Teams, built from whole reads
  T  mixed team: the instrument + one economy read + one frontier read. The
     frontier member is the frontier reader with the best recall on the OTHER
     programs; the economy member is the one that adds most to instrument +
     that frontier read on the OTHER programs. Each reader was drawn twice, so
     T is scored as the average over the four ways of taking one draw of each.
  F  frontier-only team: every frontier reader, both draws (2*NF reads).
  With an economy read priced at one fifth of a frontier read and NF = 2, T
  costs 1.2 frontier reads and F costs 4.

Statistic and rule
  d_u = (share of T's four draw choices that convict u) - 1(F convicts u);
  the estimate is the mean of d_u.
  Interval: bootstrap over units within program, the choice of T's members
  re-derived inside every resample, percentiles alpha and 1 - alpha.
    "mixed team more complete"            L >  delta
    "at least as complete, within delta"  L > -delta
    "frontier-only more complete"         U < -delta
    otherwise unresolved

Usage: mixed_team_sim.py P [NF=2] [NE=2] [alpha=0.05] [delta=0.05] [reps=400] [B=1000] [seed=20261213]
"""
import json
import sys

import numpy as np

TYPES = ["easy", "sem", "fspec", "mech", "quirk", "dark"]


def gen(rng, n, P, NF, NE, sc):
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
    return inst, XE, XF, np.arange(n) % P


def parts(inst, XE, XF):
    NF, NE = XF.shape[0], XE.shape[0]
    recF = XF.mean(axis=1)                      # used only to choose
    fonly = XF.any(axis=(0, 1)).astype(float)
    add = np.empty((NF, NE, inst.size))         # what economy e adds to instrument + frontier f
    team = np.empty((NF, NE, inst.size))
    for f in range(NF):
        base = inst[None, :] | XF[f]            # (2, n): one row per frontier draw
        for e in range(NE):
            both = base[:, None, :] | XE[e][None, :, :]          # (2, 2, n)
            add[f, e] = (XE[e][None, :, :] & ~base[:, None, :]).mean(axis=(0, 1))
            team[f, e] = both.mean(axis=(0, 1))
    return recF, add, team, fonly


def estimate(recF, add, team, fonly, prog, P, W=None):
    """Mean of d_u with members chosen on the other programs. W: (B, n) weights."""
    n = fonly.size
    if W is None:
        W = np.ones((1, n))
    tot = np.zeros(W.shape[0])
    NF, NE = add.shape[:2]
    for p in range(P):
        te = prog == p
        Wtr, Wte = W[:, ~te], W[:, te]
        f_star = np.argmax(Wtr @ recF[:, ~te].T, axis=1)
        gain = np.stack([np.stack([Wtr @ add[f, e, ~te] for e in range(NE)], axis=1) for f in range(NF)], axis=1)
        e_star = np.argmax(gain[np.arange(W.shape[0]), f_star], axis=1)
        diff = np.stack([np.stack([Wte @ (team[f, e, te] - fonly[te]) for e in range(NE)], axis=1)
                         for f in range(NF)], axis=1)
        tot += diff[np.arange(W.shape[0]), f_star, e_star]
    return tot / n


def interval(rng, inst, XE, XF, prog, P, alpha, B):
    pr = parts(inst, XE, XF)
    n = inst.size
    W = np.zeros((B, n))
    for p in range(P):
        idx = np.where(prog == p)[0]
        W[:, idx] = rng.multinomial(idx.size, np.full(idx.size, 1 / idx.size), size=B)
    b = estimate(*pr, prog, P, W)
    return float(estimate(*pr, prog, P)[0]), float(np.quantile(b, alpha)), float(np.quantile(b, 1 - alpha))


SCENARIOS = {
    "frontier subsumes the rest": dict(easy=.30, sem=.30, fspec=.15, mech=0, quirk=0, dark=.25),
    "instrument reaches 5%": dict(easy=.30, sem=.28, fspec=.15, mech=.05, quirk=0, dark=.22),
    "instrument 10%": dict(easy=.30, sem=.25, fspec=.15, mech=.10, quirk=0, dark=.20),
    "economy quirk 10%": dict(easy=.30, sem=.25, fspec=.15, mech=0, quirk=.10, dark=.20),
    "instrument 10%, quirk 10%": dict(easy=.30, sem=.20, fspec=.10, mech=.10, quirk=.10, dark=.20),
    "instrument 15%, quirk 15%": dict(easy=.25, sem=.15, fspec=.10, mech=.15, quirk=.15, dark=.20),
    "instrument 25%, quirk 10%": dict(easy=.25, sem=.15, fspec=.05, mech=.25, quirk=.10, dark=.20),
}


def main():
    a = sys.argv[1:]
    P = int(a[0])
    NF = int(a[1]) if len(a) > 1 else 2
    NE = int(a[2]) if len(a) > 2 else 2
    alpha = float(a[3]) if len(a) > 3 else 0.05
    delta = float(a[4]) if len(a) > 4 else 0.05
    reps = int(a[5]) if len(a) > 5 else 400
    B = int(a[6]) if len(a) > 6 else 1000
    seed = int(a[7]) if len(a) > 7 else 20261213
    rng = np.random.default_rng(seed)
    out = {}
    for name, sc in SCENARIOS.items():
        big = [gen(rng, 6000, P, NF, NE, sc) for _ in range(20)]
        tv = float(np.mean([estimate(*parts(i, e, f), pg, P)[0] for i, e, f, pg in big]))
        rT = float(np.mean([(parts(i, e, f)[2][0, 0]).mean() for i, e, f, pg in big]))
        rF = float(np.mean([parts(i, e, f)[3].mean() for i, e, f, pg in big]))
        for n in (60, 84, 120):
            c = dict(missL=0, missU=0, more=0, at_least=0, less=0)
            for _ in range(reps):
                inst, XE, XF, prog = gen(rng, n, P, NF, NE, sc)
                est, L, U = interval(rng, inst, XE, XF, prog, P, alpha, B)
                c["missL"] += L > tv
                c["missU"] += U < tv
                c["more"] += L > delta
                c["at_least"] += L > -delta
                c["less"] += U < -delta
            row = {k: round(v / reps, 3) for k, v in c.items()}
            out[f"{name} | n={n}"] = dict(true=round(tv, 4), recall_one_mixed_team=round(rT, 3),
                                           recall_frontier_only=round(rF, 3), **row)
            print(f"{name:28s} n={n:3d} true={tv:+.3f} (T {rT:.2f}, F {rF:.2f}) missL={row['missL']:.3f} "
                  f"missU={row['missU']:.3f} more={row['more']:.2f} at_least={row['at_least']:.2f} "
                  f"less={row['less']:.2f}", flush=True)
    json.dump(dict(P=P, NF=NF, NE=NE, alpha=alpha, delta=delta, reps=reps, B=B, seed=seed, results=out),
              open(f"mixed_team_sim_P{P}_F{NF}_E{NE}.json", "w"), indent=1)


if __name__ == "__main__":
    main()

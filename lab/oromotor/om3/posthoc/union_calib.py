"""ORO-MOTOR-03, post hoc (written after the other lab's review of e4212432, which pointed out that planner v2's
`_detect` returns the LARGEST of the total and per-episode marginal powers, while the adequacy check in planner.py
rejects if the total test OR ANY episode test rejects; the largest marginal is a lower bound on that union, so
design_bound.py's maxima are not upper bounds on the combined test's rejection probability).

Two computations, both with viscous drag as the truth at N2's exact strength, on six designs taken from the committed
design_bound.jsonl: the best subset design (A) and the five best designs with repeats (B) by that score.

  1. union_sum: at the noiseless least-squares fit of load+quad, the sum of the total test's and every episode test's
     approximate marginal powers (the same normal approximation as `_detect`). Under that approximation and at that fit,
     this is an upper bound on the union (Boole's inequality). It is still conditional on the fit.
  2. mc: the actual combined test as implemented, by simulation. Each replicate draws the motor afresh with
     MotorWorld.execute (random settling, random phase, reading noise), fits load+quad with the planner's own fit, and
     records whether the fit is rejected (not f.adequate). No approximation and no fixed fit; the price is Monte Carlo
     error (Wilson 95% interval reported). Replicate seeds 910000 + 1000 * design index + r.

Neither covers adaptive, observation-dependent policies: these are fixed designs.

Written before the run (expectations):
  U1: the A design's simulated rejection rate is below 0.10 (p 0.7);
  U2: on at least 5 of the 6 designs, the simulated rate is at least the `_detect` score minus 0.03 (p 0.7);
  U3: the best B design's simulated rate is below 0.5 (p 0.75).
python3 -s union_calib.py <design_bound.jsonl> <out.jsonl> <replicates>"""
import json
import math
import sys

import numpy as np

sys.path.insert(0, "/home/user/public-apis/lab/oromotor")
import motor as M  # noqa: E402
import planner as P1  # noqa: E402
from planner2 import Planner2  # noqa: E402

N2_DB = 1.6652958396011376e-05


def marg(s, m, z):
    return P1.phi((s - z * math.sqrt(2 * m)) / math.sqrt(2 * m + 4 * s))


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def main():
    rows = [json.loads(x) for x in open(sys.argv[1])]
    rows = [r for r in rows if r["strength"] == "N2 exact"]
    a_best = max((r for r in rows if r["subset"]), key=lambda r: r["power"])
    b_best = sorted((r for r in rows if not r["subset"]), key=lambda r: -r["power"])[:5]
    chosen = [("A", a_best)] + [("B%d" % (i + 1), r) for i, r in enumerate(b_best)]
    R = int(sys.argv[3])
    with open(sys.argv[2], "w") as fh:
        for di, (lab, r) in enumerate(chosen):
            acts = [a for a in M.ORDER for _ in range(r["counts"][a])]
            p = Planner2(M.MotorWorld({"db": N2_DB}, [["load"], ["ibias"]], 0, actions=list(M.ORDER), budget=16))
            cache = dict(p._noiseless(("visc",), np.array([N2_DB]), ["hold12"] + list(M.ORDER)))
            f0 = p.fit(("load", "quad"), data=[("hold12", cache["hold12"])] + [(a, cache[a]) for a in acts])
            n = max(f0.n - f0.k, 1)
            tot = marg(f0.ss, n, P1.Z_TOT); eps = [marg(s, m, P1.Z_EP) for s, m in zip(f0.ss_ep, f0.n_ep)]
            rej = 0; zs = []
            for k in range(R):
                w = M.MotorWorld({"db": N2_DB}, [["load"], ["ibias"]], 910000 + 1000 * di + k,
                                 actions=list(M.ORDER), budget=16)
                data = [("hold12", w.execute("hold12"))] + [(a, w.execute(a)) for a in acts]
                f = Planner2(w).fit(("load", "quad"), data=data)
                rej += int(not f.adequate); zs.append([round(f.z, 3), round(max(f.z_ep), 3)])
            lo, hi = wilson(rej, R)
            out = dict(label=lab, counts=r["counts"], cost=r["cost"], detect_score=r["power"],
                       detect_recomputed=round(max([tot] + eps), 4), total_marginal=round(tot, 4),
                       episode_marginals=[round(x, 4) for x in eps], union_sum=round(min(1.0, tot + sum(eps)), 4),
                       mc_reps=R, mc_rejections=rej, mc_rate=round(rej / R, 4), mc_wilson95=[round(lo, 4), round(hi, 4)],
                       z_tot_mean=round(float(np.mean([z[0] for z in zs])), 3),
                       z_ep_max_mean=round(float(np.mean([z[1] for z in zs])), 3))
            fh.write(json.dumps(out) + "\n"); fh.flush()
            print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()

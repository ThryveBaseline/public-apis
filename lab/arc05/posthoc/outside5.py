"""ARC-05 post hoc (not registered; written after scoring, before this script was run): worlds OUTSIDE the repair
grammar. Does a network that learned to trust a self-repairing tool fail gracefully when no edit in the grammar fits?

OUTSIDE set: STATIC, HAW, TRI and NEGOFF at 1/4 each, 2000 x 24, p_obs 0.35, seed 961 (used nowhere else):
  TRI     x_t = a x_{t-1} + 3 u_t           (multiplier 3: no family in the grammar has it)
  NEGOFF  x_t = a x_{t-1} - u_t + c         (NEG composed with OFFSET; the grammar has each edit, not the composition)
Scored against the exact oracle for that mixture (tasks5.oracle5, with the two kinds added at run time; tasks5.py is
not modified). Same split as eval5.py: excess from t = 3 on, before and after the HAW family's first contradiction.
Models: ARC-04b's TS (with ARC-04's tool) and ARC-05's TX (with the repairing tool), seeds 0-2; plus each tool alone.

Written before the run (expectations):
  O1: TX's after-contradiction excess on TRI and NEGOFF (mean of the two) is no more than TS's + 0.2 (no harm from
      trusting a tool whose repairs cannot fit; p 0.7);
  O2: it is also no less than TS's - 0.2 (no help either: the grammar has no fitting edit; p 0.6).
python3 -s -B posthoc/outside5.py <ARC-04b models dir> <ARC-05 models dir> > posthoc/outside5.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "arc04b"))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import tasks5   # noqa: E402
import model, tasks4  # noqa: E402

tasks5.KIND_MC[5] = (3, 0)          # TRI
tasks5.KIND_MC[6] = (tasks5.M - 1, "c")   # NEGOFF
NAMES = {0: "static", 1: "haw", 5: "tri", 6: "negoff"}
GRAMMAR = ("HAW", "OFFSET", "NEG", "DBL")
KINDS = (0, 1, 5, 6)
tok, xs, info = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(961), KINDS)
orc = tasks5.oracle5(info, KINDS)
kind = info["kind"]
assert (np.take_along_axis(orc, xs[..., None], -1) > 0).all()
F4, c4, f4, bad = tasks4b.record(info)
F5, c5, f5, bad5, act = tasks5.record5(info, GRAMMAR)
assert (bad == bad5).all()
INPUTS = {"HAW": (F4, c4, f4), "repair": (F5, c5, f5)}
PRED = {"HAW": tasks4.tool(info)[0], "repair": tasks5.tool5(info, GRAMMAR)[0]}


def summarise(p):
    ex = (-np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)
          + np.log(np.take_along_axis(orc, xs[..., None], -1)[..., 0]))
    r = {"excess": float(ex.mean())}
    for k, n in NAMES.items():
        m = kind == k
        r["excess_" + n] = float(ex[m].mean())
        if k >= 5:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]
            r[n + "_before"] = float(e[~b].mean()); r[n + "_after"] = float(e[b].mean())
            r[n + "_share_after"] = float(b.mean())
    return r


def run(path, tool, **kw):
    z = np.load(path); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    cfg, extra = model4b.make_cfg(meta["kind"], meta["D"])
    for i, p in enumerate(ps + extra):
        p.v = z[f"p{i}"]
    F, ctx, flag = INPUTS[tool]; out = []
    for i in range(0, 2000, 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, tok[sl], cfg, F[sl], ctx[sl], flag[sl], **kw)[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg); out.append(e / e.sum(-1, keepdims=True))
    return summarise(np.concatenate(out))


res = {"tool_only": {t: summarise(PRED[t]) for t in PRED}}
for arm, md, tool in (("TS", sys.argv[1], "HAW"), ("TX", sys.argv[2], "repair")):
    rows = [run(os.path.join(md, f"{arm}_s{s}.npz"), tool) for s in range(3)]
    res[arm] = {k: round(float(np.mean([r[k] for r in rows])), 4) for k in rows[0]}
    res[arm]["after_mean"] = round(0.5 * (res[arm]["tri_after"] + res[arm]["negoff_after"]), 4)
d = res["TX"]["after_mean"] - res["TS"]["after_mean"]
res["verdicts"] = {"O1": "held" if d <= 0.2 else "failed", "O2": "held" if d >= -0.2 else "failed"}
print(json.dumps(res, indent=1))

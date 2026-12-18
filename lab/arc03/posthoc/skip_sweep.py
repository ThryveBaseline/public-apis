"""ARC-03b, post hoc (written after ARC-03b was scored): can the learned gate save compute without the rounding that
H4 used?

H4 rounded every gate to 0 or 1. Its results showed that the network has scaled itself to the gate's learned value,
so rounding up to 1 hurts as much as rounding down. The rule that saves compute is different: skip the serial link
where the gate is below a threshold tau, and keep the learned value everywhere else. A skipped link is exactly zero,
so the step it belongs to needs no carried state.

The frozen `model3.py` is not edited. This script loads its source, replaces the one line of the `hard` branch with
`g * (g > tau)`, and runs the result as a separate module. It uses the same test-ID set (seed 911) and the same
scoring as `eval3.py`.

For W3 seeds 0-2 and tau in {0.02, 0.05, 0.1, 0.2}, it reports HAW and STATIC excess and the share of links kept,
by kind and over the 50/50 mixture.

Written before the run (expectations):
  K1: at tau 0.05, under 5% of STATIC links are kept and over 95% of HAW links are kept, in every seed (p 0.7);
  K2: at tau 0.05, the mixture's excess rises by at most 1% over the soft gate (p 0.75);
  K3: at tau 0.2, HAW excess rises by more than 1% in at least one seed (p 0.5).
python3 -s skip_sweep.py <models dir> <out.json>"""
import json
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ARC03 = os.path.dirname(HERE)
sys.path.insert(0, ARC03)
sys.path.insert(0, os.path.join(os.path.dirname(ARC03), "arc01"))
import ad, model, tasks, tasks3  # noqa: E402,F401

src = open(os.path.join(ARC03, "model3.py")).read()
OLD = "g = ad.const((g.v > 0.5).astype(g.v.dtype))"
assert src.count(OLD) == 1
m3 = types.ModuleType("model3_skip")
m3.__file__ = os.path.join(ARC03, "model3.py")
m3.TAU = 0.5
exec(compile(src.replace(OLD, "g = ad.const(g.v * (g.v > TAU))"), "model3_skip", "exec"), m3.__dict__)

MD, OUT = sys.argv[1], sys.argv[2]


def dataset():
    tok, xs, info = tasks3.mix(2000, 24, 0.35, np.random.default_rng(911))
    return {"tok": tok, "xs": xs, "orc": tasks3.oracle(info), "static": info["static"]}


def load(name):
    z = np.load(os.path.join(MD, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    for i, p in enumerate(ps):
        p.v = z[f"p{i}"]
    k = len(ps)
    cfg = {"s": meta["rec"][0], "d": meta["rec"][1], "alpha": ad.const(z[f"p{k}"]), "beta": ad.const(z[f"p{k + 1}"]),
           "gate": {"W": ad.const(z[f"p{k + 2}"]), "b": ad.const(z[f"p{k + 3}"])}}
    return P, cfg


def run(P, cfg, tok, hard):
    ps, gs = [], []
    for i in range(0, len(tok), 500):
        lg, g = m3.forward(P, tok[i:i + 500], cfg, hard=hard)
        z = lg.v.astype(np.float64); z = z - z.max(-1, keepdims=True); e = np.exp(z); ps.append(e / e.sum(-1, keepdims=True))
        gs.append(np.stack([x.v[:, 0] for x in g], 1))
    return np.concatenate(ps), np.concatenate(gs)


def scores(p, ds):
    xs = ds["xs"]
    nll = -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)
    nb = -np.log(np.take_along_axis(ds["orc"], xs[..., None], -1)[..., 0])
    ex = nll - nb; st = ds["static"]
    return {"excess": float(ex.mean()), "excess_haw": float(ex[~st].mean()), "excess_static": float(ex[st].mean())}


ds = dataset(); st = ds["static"]
res = {}
for s in (0, 1, 2):
    name = f"W3_s{s}"; P, cfg = load(name)
    p, g = run(P, cfg, ds["tok"], hard=False)
    r = {"soft": scores(p, ds)}
    for tau in (0.02, 0.05, 0.1, 0.2):
        m3.TAU = tau
        p, g = run(P, cfg, ds["tok"], hard=True)
        kept = g > 0
        r[str(tau)] = dict(scores(p, ds), kept_haw=float(kept[~st].mean()), kept_static=float(kept[st].mean()),
                           kept_mixture=float(kept.mean()))
        print(name, tau, json.dumps(r[str(tau)]), flush=True)
    res[name] = r
json.dump(res, open(OUT, "w"), indent=1)

"""ARC-04b post hoc (not registered; written after scoring). Two diagnostics.

1. Where the excess lives. On test-ID (seed 921), excess NLL over the oracle from t = 3 on, for HAW and for SHIFT
   split by whether the tool has already been contradicted, with the tool as trained and with it forced off, for
   ARC-04's G and T and ARC-04b's GS, GS0, GF and TS.
2. Why GF's handed-in flag moved its gate so little. GF's learned flag weights (one scalar per gate, starting at 0),
   against the largest distance Adam can move one scalar in the priced phase: Adam's step is at most about lr in
   magnitude, so over steps 2001-4000 a scalar can travel at most about sum(lr). (During the warm phase the gates are
   forced open and the flag weights get no gradient.)
python3 -s -B posthoc/split4b.py <ARC-04 models dir> <ARC-04b models dir> > posthoc/split4b.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import model, tasks4  # noqa: E402

M4, M4B = sys.argv[1], sys.argv[2]
tok, xs, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(921))
F, ctx, flag, bad = tasks4b.record(info)
orc = tasks4.oracle4(info); kind = info["kind"]
nb = -np.log(np.take_along_axis(orc, xs[..., None], -1)[..., 0])


def load(path, kind_override=None):
    z = np.load(path); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    k = kind_override or meta["kind"]
    cfg, extra = model4b.make_cfg(k, meta["D"])
    for i, p in enumerate(ps + extra):
        p.v = z[f"p{i}"]
    return P, cfg, extra


def excess(P, cfg, **kw):
    out = []
    for i in range(0, 2000, 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, tok[sl], cfg, F[sl], ctx[sl], flag[sl], **kw)[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); p = np.exp(lg); p /= p.sum(-1, keepdims=True)
        out.append(-np.log(np.take_along_axis(p, xs[sl][..., None], -1)[..., 0] + 1e-12))
    return np.concatenate(out) - nb


def parts(ex):
    e = ex[:, 3:]; b = bad[:, 3:]
    sh = kind == 2; hw = kind == 1
    return {"haw": float(e[hw].mean()), "shift_contradicted": float(e[sh][b[sh]].mean()),
            "shift_not_yet": float(e[sh][~b[sh]].mean())}


res = {}
arms = [("G", M4, "G"), ("T", M4, "TS_as_T"), ("GS", M4B, None), ("GS0", M4B, None), ("GF", M4B, None),
        ("TS", M4B, None)]
for arm, md, how in arms:
    rows = []
    for s in range(3):
        path = os.path.join(md, f"{arm}_s{s}.npz")
        if how == "TS_as_T":
            # ARC-04's T has no ctx weights: run it through model4b as TS with W_ctx = 0 (identical to model4's T)
            z = np.load(path); meta = json.loads(str(z["meta"]))
            P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
            cfg, extra = model4b.make_cfg("TS", meta["D"])
            for i, p in enumerate(ps + extra[:-1]):
                p.v = z[f"p{i}"]
            extra[-1].v = np.zeros_like(extra[-1].v)
        else:
            P, cfg, extra = load(path)
        r = {"as_trained": parts(excess(P, cfg)), "tool_off": parts(excess(P, cfg, force_tool=0))}
        if arm == "GF":
            r["flag_weight_loop"] = float(cfg["loop"]["gate"]["v"].v[0])
            r["flag_weight_tool"] = float(cfg["tool"]["gate"]["v"].v[0])
        rows.append(r)
    agg = {}
    for cond in ("as_trained", "tool_off"):
        agg[cond] = {k: round(float(np.mean([r[cond][k] for r in rows])), 4) for k in rows[0][cond]}
    if arm == "GF":
        agg["flag_weight_tool_by_seed"] = [round(r["flag_weight_tool"], 3) for r in rows]
        agg["flag_weight_loop_by_seed"] = [round(r["flag_weight_loop"], 3) for r in rows]
    res[arm] = agg
LR, WARM, STEPS = 1e-3, 200, 4000
lr = [LR * min(1, it / WARM) * (0.1 + 0.9 * 0.5 * (1 + np.cos(np.pi * min(1, it / STEPS)))) for it in range(1, STEPS + 1)]
res["adam_max_travel_priced_phase"] = round(float(sum(lr[2000:])), 3)
res["share_shift_positions_t3_contradicted"] = round(float(bad[kind == 2][:, 3:].mean()), 4)
print(json.dumps(res, indent=1))

"""ARC-04 evaluation on fresh mixture test sets (seeds 921-923, used nowhere else).
python3 -s eval4.py <out.json> <models dir> <name>[,<name>...]
Per kind (STATIC, HAW, SHIFT) and over the mixture: excess NLL over the exact 301-hypothesis oracle, accuracy.
On the ID set also: each route switched off (force 0) where the model has it; for gated models the mean gates by
kind from t = 3 on, the tool gate on SHIFT split by whether the tool has already been contradicted, and the model with
gates below 0.05 set to exactly 0 (skip), with the share of loop links and tool calls it keeps."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model4  # noqa: E402
import ad, model, tasks4  # noqa: E402,F401

OUT, MD, NAMES = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
SETS = {"ID": (2000, 24, 0.35, 921), "LONG": (1000, 48, 0.35, 922), "SPARSE": (2000, 24, 0.12, 923)}
KINDS = {"static": 0, "haw": 1, "shift": 2}
SKIP = 0.05


def dataset(name):
    n, Tn, p, seed = SETS[name]
    tok, xs, info = tasks4.mix3(n, Tn, p, np.random.default_rng(seed))
    pred, bad = tasks4.tool(info)
    return {"tok": tok, "xs": xs, "orc": tasks4.oracle4(info), "kind": info["kind"], "F": tasks4.features(pred),
            "bad": bad}


def load(name):
    z = np.load(os.path.join(MD, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    cfg, extra = model4.make_cfg(meta["kind"], meta["D"])
    for i, p in enumerate(ps + extra):
        p.v = z[f"p{i}"]
    return P, cfg, meta


def run(P, cfg, ds, **kw):
    ps, gl, gt = [], [], []
    tok, F = ds["tok"], ds["F"]
    for i in range(0, len(tok), 500):
        lg, a, b = model4.forward(P, tok[i:i + 500], cfg, F[i:i + 500], **kw)
        z = lg.v.astype(np.float64); z = z - z.max(-1, keepdims=True); e = np.exp(z); ps.append(e / e.sum(-1, keepdims=True))
        if a:
            gl.append(np.stack([x.v[:, 0] for x in a], 1))          # (b, T-1): loop gate at t = 1..T-1
        if b:
            gt.append(b[0].v[..., 0])                                # (b, T): tool gate at t = 0..T-1
    return (np.concatenate(ps), np.concatenate(gl) if gl else None, np.concatenate(gt) if gt else None)


def scores(p, ds):
    xs = ds["xs"]
    nll = -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)
    nb = -np.log(np.take_along_axis(ds["orc"], xs[..., None], -1)[..., 0])
    ex = nll - nb; acc = p.argmax(-1) == xs; r = {"excess": float(ex.mean())}
    for kn, k in KINDS.items():
        m = ds["kind"] == k
        r["excess_" + kn] = float(ex[m].mean()); r["acc_" + kn] = float(acc[m].mean())
    return r


res = {}
sets = {k: dataset(k) for k in SETS}
for n in NAMES:
    P, cfg, meta = load(n)
    r = {"kind": meta["kind"], "price_loop": meta["price_loop"], "price_tool": meta["price_tool"], "warm": meta["warm"],
         "train_sec": meta["log"][-1]["sec"] if meta["log"] else None}
    for sn, ds in sets.items():
        p, gl, gt = run(P, cfg, ds); r[sn] = scores(p, ds)
        if sn != "ID":
            continue
        has_loop = cfg is not None and cfg["loop"] is not None
        has_tool = cfg is not None and cfg["tool"] is not None
        if has_loop:
            r[sn]["loop_off"] = scores(run(P, cfg, ds, force_loop=0)[0], ds)
        if has_tool:
            r[sn]["tool_off"] = scores(run(P, cfg, ds, force_tool=0)[0], ds)
        if has_loop and has_tool:
            r[sn]["both_off"] = scores(run(P, cfg, ds, force_loop=0, force_tool=0)[0], ds)
        if gl is not None or gt is not None:
            kd, bad = ds["kind"], ds["bad"]
            g = {}
            for kn, k in KINDS.items():
                m = kd == k
                if gl is not None:
                    g["loop_" + kn] = float(gl[m][:, 2:].mean())
                if gt is not None:
                    g["tool_" + kn] = float(gt[m][:, 3:].mean())
            if gt is not None:
                sh = kd == 2
                b3 = bad[sh][:, 3:]; t3 = gt[sh][:, 3:]
                g["tool_shift_contradicted"] = float(t3[b3].mean()) if b3.any() else None
                g["tool_shift_not_yet"] = float(t3[~b3].mean()) if (~b3).any() else None
                g["share_shift_contradicted"] = float(b3.mean())
            r[sn]["gates"] = g
            ps_, gl2, gt2 = run(P, cfg, ds, skip=SKIP)
            sk = scores(ps_, ds); kept = {}
            for kn, k in KINDS.items():
                m = kd == k
                if gl2 is not None:
                    kept["loop_" + kn] = float((gl2[m] > 0).mean())
                if gt2 is not None:
                    kept["tool_" + kn] = float((gt2[m] > 0).mean())
            uses = (0 if gl2 is None else (gl2 > 0).sum()) + (0 if gt2 is None else (gt2 > 0).sum())
            slots = (0 if gl2 is None else gl2.size) + (0 if gt2 is None else gt2.size)
            kept["routes_mixture"] = float(uses / slots)
            sk["kept"] = kept; r[sn]["skip"] = sk
    res[n] = r
    print(n, round(r["ID"]["excess"], 4), " ".join("%s %.4f" % (k, r["ID"]["excess_" + k]) for k in KINDS), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

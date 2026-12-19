"""ARC-08 evaluation. python3 -s eval8.py <out.json> <name>=<model.npz>[,<name>=<model.npz>...]
Sets (2000 x 24, p_obs 0.35; each scored against the exact oracle for its own mixture):
  ID (seed 921), NOVEL (951), OUT (971), TRI (981): ARC-06's sets, rebuilt identically;
  FAR: STATIC, HAW, SQR, FIB (tasks8.mix8, seed 993, new; oracle8). SQR is a training world for LXS (descriptive for
  that arm); FIB is in no arm's training.
A model's record comes from its meta: tool "lazy" -> tasks8.record8; tool "repair" -> ARC-05's repairing tool
(tasks6.record6, width 2); otherwise ARC-04's HAW tool (ARC-04b's TS).
Per model and set: excess NLL and accuracy over the mixture and by kind; for kinds 2 and up, excess from t = 3 on
before/after the HAW family's first contradiction; and after positions split by whether the LAZY tool has grown at
that position (a property of the sequence; the same split for every model).
Tool alone (descriptive): the LAZY and repairing tools' predictives mixed with 2% uniform, same summaries; and the
LAZY tool's hypothesis-steps per sequence and wall time on each set."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tasks8  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import model6  # noqa: E402
import tasks6  # noqa: E402
import tasks5  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc04b"))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import model, tasks4  # noqa: E402

OUT = sys.argv[1]
SPECS = [x.split("=", 1) for x in sys.argv[2].split(",")]
NAMES = tasks8.NAMES
M = 7


def make_sets():
    raw = {}
    tok, xs, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(921))
    raw["ID"] = (tok, xs, info, tasks4.oracle4(info))
    for sn, seed, kinds in (("NOVEL", 951, (0, 1, 3, 4)), ("OUT", 971, (0, 1, 6, 7)), ("TRI", 981, (0, 1, 5))):
        tok, xs, info = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(seed), kinds)
        raw[sn] = (tok, xs, info, tasks5.oracle5(info, kinds))
    tok, xs, info = tasks8.mix8(2000, 24, 0.35, np.random.default_rng(993), (0, 1, 8, 9))
    raw["FAR"] = (tok, xs, info, tasks8.oracle8(info, (0, 1, 8, 9)))
    out = {}
    for sn, (tok, xs, info, orc) in raw.items():
        F, ctx, flag, bad = tasks4b.record(info)
        R2 = tasks6.record6(info, 2)
        t0 = time.time(); L8 = tasks8.record8(info); tl = time.time() - t0
        out[sn] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad, "grown": L8[4],
                   "HAW": (F, ctx, flag), "repair2": R2[:3], "lazy": L8[:3], "lazy_cost": dict(L8[5], sec=tl),
                   "pred_lazy": tasks8.lazy_tool(info)[0], "pred_repair": tasks5.tool5(info, tasks6.GRAMMAR)[0]}
    return out


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def summarise(p, ds):
    xs, kind, bad, gr = ds["xs"], ds["kind"], ds["bad"], ds["grown"]
    ex = nll(p, xs) - nll(ds["orc"], xs); acc = p.argmax(-1) == xs
    r = {"excess": float(ex.mean()), "acc": float(acc.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean()); r["acc_" + n] = float(acc[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]; g = gr[m][:, 3:]
            r[n + "_before"] = mean_or_none(e[~b]); r[n + "_after"] = mean_or_none(e[b])
            r[n + "_share_after"] = float(b.mean())
            r[n + "_after_pregrowth"] = mean_or_none(e[b & ~g]); r[n + "_after_grown"] = mean_or_none(e[b & g])
            r[n + "_share_grown_of_after"] = float((b & g).sum() / max(b.sum(), 1))
    return r


def run(P, cfg, ds, key):
    F, ctx, flag = ds[key]; ps = []
    for i in range(0, len(ds["tok"]), 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, ds["tok"][sl], cfg, F[sl], ctx[sl], flag[sl])[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg); ps.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(ps)


sets = make_sets()
res = {"tool_only": {}}
for sn, ds in sets.items():
    res["tool_only"][sn] = {t: summarise(0.98 * ds["pred_" + t] + 0.02 / M, ds) for t in ("lazy", "repair")}
    res["tool_only"][sn]["lazy_cost"] = ds["lazy_cost"]
for name, path in SPECS:
    z = np.load(path); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    tool = meta.get("tool")
    if tool in ("lazy", "repair"):
        key = "lazy" if tool == "lazy" else "repair2"
        assert int(meta.get("ctx_dim", 2)) == 2
        cfg, extra = model6.make_cfg(meta["D"], 2)
    else:
        key = "HAW"; cfg, extra = model4b.make_cfg(meta["kind"], meta["D"])
    allp = ps + extra
    assert len(allp) == len([f for f in z.files if f != "meta"])
    for i, p in enumerate(allp):
        assert p.v.shape == z[f"p{i}"].shape
        p.v = z[f"p{i}"]
    r = {"kind": meta["kind"], "arm": meta.get("arm"), "record": key}
    for sn, ds in sets.items():
        r[sn] = summarise(run(P, cfg, ds, key), ds)
    res[name] = r
    print(name, key, " ".join("%s %.4f" % (sn, r[sn]["excess"]) for sn in sets), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

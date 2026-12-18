"""ARC-07 evaluation. python3 -s eval7.py <out.json> <name>=<model.npz>[,<name>=<model.npz>...]
The four sets are ARC-06's (eval6.py), rebuilt with the same seeds: ID (921), NOVEL (951), OUT (971), TRI (981).
Models:
  kind "P" (plain transformer, no tool): model.forward, with meta["H"] heads (4 if absent: ARC-04's P);
  tool "repair": ARC-06's TS model with the repairing tool's record of width meta["ctx_dim"] (2 if absent).
Per model and set: eval6.py's summary (excess and accuracy by kind; before/after the first contradiction; after
positions by the count of failed repairs). Costs: parameter count; training wall time from the model's own log (last
logged "sec", which excludes saving); evaluation wall time of the network's forward passes over the set; and, for
tool models, the wall time of computing the tool's record for the set (the tool's share of the cost)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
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
NAMES = tasks6.NAMES


def make_sets():
    raw = {}
    tok, xs, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(921))
    raw["ID"] = (tok, xs, info, tasks4.oracle4(info))
    for sn, seed, kinds in (("NOVEL", 951, (0, 1, 3, 4)), ("OUT", 971, (0, 1, 6, 7)), ("TRI", 981, (0, 1, 5))):
        tok, xs, info = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(seed), kinds)
        raw[sn] = (tok, xs, info, tasks5.oracle5(info, kinds))
    out = {}
    for sn, (tok, xs, info, orc) in raw.items():
        F, ctx, flag, bad = tasks4b.record(info)
        t0 = time.time(); R2 = tasks6.record6(info, 2); t2 = time.time() - t0
        t0 = time.time(); R3 = tasks6.record6(info, 3); t3 = time.time() - t0
        out[sn] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad,
                   "count": tasks6.contra_count(R2[1]), "repair2": R2[:3], "repair3": R3[:3],
                   "tool_sec": {"repair2": t2, "repair3": t3}}
    return out


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def summarise(p, ds):
    xs, kind, bad, cnt = ds["xs"], ds["kind"], ds["bad"], ds["count"]
    ex = nll(p, xs) - nll(ds["orc"], xs); acc = p.argmax(-1) == xs
    r = {"excess": float(ex.mean()), "acc": float(acc.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean()); r["acc_" + n] = float(acc[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]; c = cnt[m][:, 3:]
            r[n + "_before"] = mean_or_none(e[~b]); r[n + "_after"] = mean_or_none(e[b])
            r[n + "_share_after"] = float(b.mean())
            for lab, sel in (("c1", c == 1), ("c2", c == 2), ("c3p", c >= 3)):
                r[f"{n}_after_{lab}"] = mean_or_none(e[b & sel])
    return r


def softmax(lg):
    lg = lg.astype(np.float64); lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg)
    return e / e.sum(-1, keepdims=True)


def run(fwd, ds):
    ps = []; t0 = time.time()
    for i in range(0, len(ds["tok"]), 500):
        ps.append(softmax(fwd(slice(i, i + 500))))
    return np.concatenate(ps), time.time() - t0


sets = make_sets()
res = {}
for name, path in SPECS:
    z = np.load(path); meta = json.loads(str(z["meta"]))
    if meta["kind"] == "P":
        P = model.init_params(56, meta["D"], meta["L"], 7, 0, H=meta.get("H", 4)); ps = model.base_params(P); extra = []
        key = None
    else:
        assert meta.get("tool") == "repair"
        P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
        width = int(meta.get("ctx_dim", 2)); key = f"repair{width}"
        cfg, extra = model6.make_cfg(meta["D"], width)
    allp = ps + extra
    assert len(allp) == len([f for f in z.files if f != "meta"])
    for i, p in enumerate(allp):
        assert p.v.shape == z[f"p{i}"].shape
        p.v = z[f"p{i}"]
    log = meta.get("log") or []
    r = {"kind": meta["kind"], "arm": meta.get("arm"), "params": int(sum(p.v.size for p in allp)),
         "train_sec_logged": log[-1]["sec"] if log else None, "steps": meta.get("steps")}
    for sn, ds in sets.items():
        if key is None:
            fwd = lambda sl, ds=ds: model.forward(P, ds["tok"][sl], None).v
        else:
            F, ctx, flag = ds[key]
            fwd = lambda sl, F=F, ctx=ctx, flag=flag, ds=ds: model4b.forward(P, ds["tok"][sl], cfg, F[sl], ctx[sl],
                                                                             flag[sl])[0].v
        p, sec = run(fwd, ds)
        r[sn] = summarise(p, ds); r[sn]["net_sec"] = sec
        r[sn]["tool_sec"] = ds["tool_sec"][key] if key else 0.0
    res[name] = r
    print(name, r["params"], " ".join("%s %.4f" % (sn, r[sn]["excess"]) for sn in sets), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

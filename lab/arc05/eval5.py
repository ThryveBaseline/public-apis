"""ARC-05 evaluation. python3 -s eval5.py <out.json> <name>=<model.npz>[,<name>=<model.npz>...]
Sets: ID = tasks4.mix3(2000 x 24, p_obs 0.35, seed 921), ARC-04's ID set, scored against oracle4;
      NOVEL = tasks5.mix5(2000 x 24, p_obs 0.35, seed 951, kinds STATIC, HAW, NEG, DBL), scored against oracle5 for
      that mixture. NEG and DBL never occur in training.
A model's tool comes from its meta: "repair" -> tasks5's repairing tool (grammar in meta); otherwise ARC-04's tool.
A name containing "+repair" runs a model whose meta says otherwise with the repairing tool (descriptive only).
For each model and set: excess NLL over the oracle and accuracy, by kind and over the mixture; for SHIFT, NEG and DBL,
excess from t = 3 on split by whether the HAW family has been contradicted (before / after); the same with the tool
forced off. For each set, the same quantities for each tool's own predictive, without any network (tool_only)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "arc04b"))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import tasks5   # noqa: E402
import model, tasks4  # noqa: E402

OUT = sys.argv[1]
SPECS = [x.split("=", 1) for x in sys.argv[2].split(",")]
GRAMMAR = ("HAW", "OFFSET", "NEG", "DBL")
NAMES = {0: "static", 1: "haw", 2: "shift", 3: "neg", 4: "dbl"}


def make_sets():
    tok, xs, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(921))
    sets = {"ID": (tok, xs, info, tasks4.oracle4(info))}
    tok, xs, info = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(951), (0, 1, 3, 4))
    sets["NOVEL"] = (tok, xs, info, tasks5.oracle5(info, (0, 1, 3, 4)))
    out = {}
    for k, (tok, xs, info, orc) in sets.items():
        F, ctx, flag, bad = tasks4b.record(info)
        R = tasks5.record5(info, GRAMMAR)
        out[k] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad,
                  "HAW": (F, ctx, flag), "repair": R[:3], "active": R[4],
                  "pred_HAW": tasks4.tool(info)[0], "pred_repair": tasks5.tool5(info, GRAMMAR)[0]}
    return out


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def summarise(p, ds):
    xs, kind, bad = ds["xs"], ds["kind"], ds["bad"]
    ex = nll(p, xs) - nll(ds["orc"], xs); acc = p.argmax(-1) == xs
    r = {"excess": float(ex.mean()), "acc": float(acc.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean()); r["acc_" + n] = float(acc[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]
            r[n + "_before"] = float(e[~b].mean()); r[n + "_after"] = float(e[b].mean())
            r[n + "_share_after"] = float(b.mean())
    return r


def run(P, cfg, ds, tool, **kw):
    F, ctx, flag = ds[tool]; ps = []
    for i in range(0, len(ds["tok"]), 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, ds["tok"][sl], cfg, F[sl], ctx[sl], flag[sl], **kw)[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg); ps.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(ps)


sets = make_sets()
res = {"tool_only": {}}
for sn, ds in sets.items():
    res["tool_only"][sn] = {t: summarise(ds["pred_" + t], ds) for t in ("HAW", "repair")}
    k = ds["kind"]; b = ds["bad"][:, 3:]; a = ds["active"][:, 3:]
    res["tool_only"][sn]["repair_active_true_after"] = {
        NAMES[int(kk)]: float((a[k == kk][b[k == kk]] == {2: 1, 3: 2, 4: 3}[int(kk)]).mean())
        for kk in np.unique(k) if kk >= 2}
for name, path in SPECS:
    z = np.load(path); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    cfg, extra = model4b.make_cfg(meta["kind"], meta["D"])
    for i, p in enumerate(ps + extra):
        p.v = z[f"p{i}"]
    tool = "repair" if (meta.get("tool") == "repair" or "+repair" in name) else "HAW"
    r = {"kind": meta["kind"], "tool": tool}
    for sn, ds in sets.items():
        r[sn] = summarise(run(P, cfg, ds, tool), ds)
        r[sn]["tool_off"] = summarise(run(P, cfg, ds, tool, force_tool=0), ds)
    res[name] = r
    print(name, tool, " ".join("%s %.4f" % (sn, r[sn]["excess"]) for sn in sets), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

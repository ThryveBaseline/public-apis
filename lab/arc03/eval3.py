"""ARC-03 evaluation on fresh mixture test sets (seeds 911-913, never used in development or training).
python3 -s eval3.py <out.json> <models dir> <name>[,<name>...]
Per kind (HAW, STATIC): excess NLL over the exact mixture oracle, accuracy. For gated models also: mean gate by kind,
by position and by gap since the last revealed state; the same model with gates rounded (hard), all open, all shut;
and the share of serial links the rounded gate keeps."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model3  # noqa: E402
import ad, model, tasks, tasks3  # noqa: E402

OUT, MD, NAMES = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
SETS = {"ID": (2000, 24, 0.35, 911), "LONG": (1000, 48, 0.35, 912), "SPARSE": (2000, 24, 0.12, 913)}


def dataset(name):
    n, Tn, p, seed = SETS[name]
    tok, xs, info = tasks3.mix(n, Tn, p, np.random.default_rng(seed))
    return {"tok": tok, "xs": xs, "orc": tasks3.oracle(info), "static": info["static"], "gap": tasks.gap_since_obs(info)}


def load(name):
    z = np.load(os.path.join(MD, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    for i, p in enumerate(ps):
        p.v = z[f"p{i}"]
    cfg = None; k = len(ps)
    if meta["rec"]:
        cfg = {"s": meta["rec"][0], "d": meta["rec"][1], "alpha": ad.const(z[f"p{k}"]), "beta": ad.const(z[f"p{k + 1}"]),
               "gate": None}
        if meta["kind"] == "gated":
            cfg["gate"] = {"W": ad.const(z[f"p{k + 2}"]), "b": ad.const(z[f"p{k + 3}"])}
    return P, cfg, meta


def run(P, cfg, tok, **kw):
    ps, gs = [], []
    for i in range(0, len(tok), 500):
        lg, g = model3.forward(P, tok[i:i + 500], cfg, **kw)
        z = lg.v.astype(np.float64); z = z - z.max(-1, keepdims=True); e = np.exp(z); ps.append(e / e.sum(-1, keepdims=True))
        if g:
            gs.append(np.stack([x.v[:, 0] for x in g], 1))        # (b, T-1): gate at t = 1..T-1
    return np.concatenate(ps), (np.concatenate(gs) if gs else None)


def scores(p, ds):
    xs = ds["xs"]
    nll = -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)
    nb = -np.log(np.take_along_axis(ds["orc"], xs[..., None], -1)[..., 0])
    ex = nll - nb; acc = p.argmax(-1) == xs; st = ds["static"]
    return {"excess": float(ex.mean()), "excess_haw": float(ex[~st].mean()), "excess_static": float(ex[st].mean()),
            "acc_haw": float(acc[~st].mean()), "acc_static": float(acc[st].mean())}


res = {}
sets = {k: dataset(k) for k in SETS}
for n in NAMES:
    P, cfg, meta = load(n); r = {"kind": meta["kind"], "lambda": meta.get("lambda"), "rec": meta["rec"],
                                 "train_sec": meta["log"][-1]["sec"] if meta["log"] else None}
    for sn, ds in sets.items():
        p, g = run(P, cfg, ds["tok"]); r[sn] = scores(p, ds)
        if g is not None:
            st = ds["static"]; gap = ds["gap"][:, 1:]
            r[sn]["gate_haw"] = float(g[~st].mean()); r[sn]["gate_static"] = float(g[st].mean())
            r[sn]["gate_static_t3plus"] = float(g[st][:, 2:].mean()); r[sn]["gate_haw_t3plus"] = float(g[~st][:, 2:].mean())
            r[sn]["gate_haw_by_gap"] = {f"{lo}-{hi}": float(g[~st][(gap[~st] >= lo) & (gap[~st] <= hi)].mean())
                                        for lo, hi in [(1, 2), (3, 4), (5, 8), (9, 10 ** 6)]
                                        if ((gap[~st] >= lo) & (gap[~st] <= hi)).any()}
            ph, gh = run(P, cfg, ds["tok"], hard=True)
            r[sn]["hard"] = scores(ph, ds)
            r[sn]["hard_links_kept_haw"] = float(gh[~st].mean()); r[sn]["hard_links_kept_static"] = float(gh[st].mean())
            r[sn]["force_open"] = scores(run(P, cfg, ds["tok"], force=1)[0], ds)
            r[sn]["force_shut"] = scores(run(P, cfg, ds["tok"], force=0)[0], ds)
    res[n] = r; print(n, round(r["ID"]["excess_haw"], 4), round(r["ID"]["excess_static"], 4), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

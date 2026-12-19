"""ARC-10 evaluation. python3 -s eval10.py <out.json> <scratch>
No training: every model is reused from an earlier experiment (MODELS.sha256), seeds k = 0, 1, 2:
  LX0_s<k>, LXS_s<k>   ARC-08's models with the LAZY (growing) tool       <scratch>/arc08/models/
  P64_s<k>             ARC-04's plain transformer (201,792 parameters)    <scratch>/arc04/models/P_s<k>.npz
  TX_s<k>              ARC-05's model with the repairing tool             <scratch>/arc05/models/
  TXO_s<k>             ARC-06's TX trained with one outside world         <scratch>/arc06/models/
  P256_s<k>            ARC-07's plain transformer, 16x P64's parameters   <scratch>/arc07/models/
Set groups (2000 x 24 each, p_obs 0.35, each scored against the exact oracle of its own mixture):
  TEST: fresh seeds, never generated before this file was hashed: ID 3021, NOVEL 3051, OUT 3071, TRI 3081, FAR 3093.
  REF:  ARC-08's sets (921, 951, 971, 981, 993), for comparison with ARC-08 and ARC-09 (descriptive).
Systems (weigh10.py), per seed k, with G = LX0_s<k>, P = P64_s<k>, T = TX_s<k>:
  GP_FULL     full([G, P])
  GP_RESET    reset([G, P], growth): the comparison restarts where the LAZY tool grows (primary system)
  GP_SPEC     spec([G, P], growth)
  GP_RESETL   GP_RESET's mixture after the repairing tool's first contradiction, G alone before it (lazy)
  GSP_RESET   reset([LXS_s<k>, P], growth) (descriptive)
  TP_FULL     full([T, P])  (ARC-09's TEAMEAGER)
  TP_RESETR   reset([T, P], repair): the comparison restarts at every repair of the repairing tool
  GP_HIND     hindsight([G, P]) (reference)
Per model or system and set: excess NLL over the oracle; by kind; for kinds 2 and up, excess from t = 3 on
before/after the HAW family's first contradiction, and after positions split by whether the LAZY tool has grown
(a property of the sequence, the same for every system). Diagnostics: the mean weight on G at after positions,
split by growth, for GP_FULL, GP_RESET and GP_SPEC; each member's forward-pass seconds."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weigh10 as W  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc08"))
import tasks8  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import model6  # noqa: E402
import tasks6  # noqa: E402
import tasks5  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc04b"))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import model, tasks4  # noqa: E402

NAMES = tasks8.NAMES
M = 7
GROUPS = {"TEST": dict(ID=3021, NOVEL=3051, OUT=3071, TRI=3081, FAR=3093),
          "REF": dict(ID=921, NOVEL=951, OUT=971, TRI=981, FAR=993)}
MEMBERS = {"LX0": "arc08/models/LX0_s{k}.npz", "LXS": "arc08/models/LXS_s{k}.npz", "P64": "arc04/models/P_s{k}.npz",
           "TX": "arc05/models/TX_s{k}.npz", "TXO": "arc06/models/TXO_s{k}.npz", "P256": "arc07/models/P256_s{k}.npz"}


def make_sets(seeds):
    raw = {}
    tok, xs, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(seeds["ID"]))
    raw["ID"] = (tok, xs, info, tasks4.oracle4(info))
    for sn, kinds in (("NOVEL", (0, 1, 3, 4)), ("OUT", (0, 1, 6, 7)), ("TRI", (0, 1, 5))):
        tok, xs, info = tasks5.mix5(2000, 24, 0.35, np.random.default_rng(seeds[sn]), kinds)
        raw[sn] = (tok, xs, info, tasks5.oracle5(info, kinds))
    tok, xs, info = tasks8.mix8(2000, 24, 0.35, np.random.default_rng(seeds["FAR"]), (0, 1, 8, 9))
    raw["FAR"] = (tok, xs, info, tasks8.oracle8(info, (0, 1, 8, 9)))
    out = {}
    for sn, (tok, xs, info, orc) in raw.items():
        _, _, _, bad = tasks4b.record(info)
        R2 = tasks6.record6(info, 2); L8 = tasks8.record8(info)
        cnt = tasks6.contra_count(R2[1])
        out[sn] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad, "obs": info["obs"],
                   "trig": cnt >= 1, "repair": W.increments(cnt), "grown": L8[4], "growth": W.first_true(L8[4]),
                   "rec": R2[:3], "lazy": L8[:3]}
    return out


def load(path):
    z = np.load(path); meta = json.loads(str(z["meta"]))
    if meta["kind"] == "P":
        P = model.init_params(56, meta["D"], meta["L"], 7, 0, H=meta.get("H", 4)); base = None; extra = []
    else:
        assert meta.get("tool") in ("lazy", "repair") and int(meta.get("ctx_dim", 2)) == 2
        P = model.init_params(56, meta["D"], meta["L"], 7, 0); base, extra = model6.make_cfg(meta["D"], 2)
    allp = model.base_params(P) + extra
    assert len(allp) == len([f for f in z.files if f != "meta"])
    for i, p in enumerate(allp):
        assert p.v.shape == z[f"p{i}"].shape
        p.v = z[f"p{i}"]
    return meta, P, base


def predict(meta, P, base, ds):
    tok = ds["tok"]
    if meta["kind"] == "P":
        f = lambda sl: model.forward(P, tok[sl], None).v
    else:
        F, ctx, flag = ds["lazy"] if meta["tool"] == "lazy" else ds["rec"]
        f = lambda sl: model4b.forward(P, tok[sl], base, F[sl], ctx[sl], flag[sl])[0].v
    out = []; t0 = time.time()
    for i in range(0, len(tok), 500):
        lg = f(slice(i, i + 500)).astype(np.float64); lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg)
        out.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(out), time.time() - t0


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def summarise(p, ds):
    xs, kind, bad, gr = ds["xs"], ds["kind"], ds["bad"], ds["grown"]
    ex = W.nll(p, xs) - W.nll(ds["orc"], xs)
    r = {"excess": float(ex.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]; g = gr[m][:, 3:]
            r[n + "_after"] = mean_or_none(e[b]); r[n + "_after_pregrowth"] = mean_or_none(e[b & ~g])
            r[n + "_after_grown"] = mean_or_none(e[b & g])
    return r


def weight_diag(w, ds):
    b = ds["bad"].copy(); b[:, :3] = False; g = ds["grown"]; out = {}
    for k in np.unique(ds["kind"]):
        if k < 2:
            continue
        m = (ds["kind"] == k)[:, None]
        out[NAMES[int(k)]] = {"pregrowth": mean_or_none(w[0][b & ~g & m]), "grown": mean_or_none(w[0][b & g & m])}
    return out


if __name__ == "__main__":
    OUT, SCR = sys.argv[1], sys.argv[2]
    res = {}
    for gname, seeds in GROUPS.items():
        sets = make_sets(seeds)
        res[gname] = {"sets": {sn: {"share_seq_grown": float(ds["grown"].any(1).mean()),
                                    "share_seq_triggered": float(ds["trig"].any(1).mean())}
                               for sn, ds in sets.items()}}
        for k in range(3):
            loaded = {n: load(os.path.join(SCR, p.format(k=k))) for n, p in MEMBERS.items()}
            for sn, ds in sets.items():
                pr = {}
                for n, (meta, P, base) in loaded.items():
                    pr[n], sec = predict(meta, P, base, ds)
                    res[gname].setdefault(f"{n}_s{k}", {})[sn] = dict(summarise(pr[n], ds), net_sec=sec)
                G, P, T = pr["LX0"], pr["P64"], pr["TX"]
                wd = {"GP_FULL": W.full([G, P], ds), "GP_RESET": W.reset([G, P], ds, ds["growth"]),
                      "GP_SPEC": W.spec([G, P], ds, ds["growth"])}
                sysd = {n: W.mix([G, P], w) for n, w in wd.items()}
                sysd["GP_RESETL"] = np.where(ds["trig"][..., None], sysd["GP_RESET"], G)
                sysd["GSP_RESET"] = W.mix([pr["LXS"], P], W.reset([pr["LXS"], P], ds, ds["growth"]))
                sysd["TP_FULL"] = W.mix([T, P], W.full([T, P], ds))
                sysd["TP_RESETR"] = W.mix([T, P], W.reset([T, P], ds, ds["repair"]))
                hw, best = W.hindsight([G, P], ds); sysd["GP_HIND"] = W.mix([G, P], hw)
                for n, q in sysd.items():
                    res[gname].setdefault(f"{n}_s{k}", {})[sn] = summarise(q, ds)
                for n, w in wd.items():
                    res[gname][f"{n}_s{k}"][sn]["weight_G"] = weight_diag(w, ds)
                res[gname][f"GP_HIND_s{k}"][sn]["share_G"] = float((best == 0).mean())
            print(gname, "seed", k, flush=True)
    json.dump(res, open(OUT, "w"), indent=1)

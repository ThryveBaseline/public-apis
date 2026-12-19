"""ARC-09 evaluation. python3 -s eval9.py <out.json> <name>=<model.npz>[,<name>=<model.npz>...]
Names: S_s<k> and SO_s<k> (supernets), TX_s<k> and TXO_s<k> (ARC-05/06 tool models), P64_s<k> (ARC-04's plain
model). Seeds k = 0, 1, 2.

Sets: ARC-08's five, rebuilt identically: ID (921), NOVEL (951), OUT (971), TRI (981), FAR (993). 2000 x 24 each,
p_obs 0.35, each scored against the exact oracle of its own mixture. Every tool model reads the repairing tool's
record of width 2 (tasks6.record6).

Per model or system and set: excess NLL over the oracle, accuracy, excess by kind, and for kinds 2 and up the excess
from t = 3 before and after the HAW family's first contradiction (eval6's split).

Systems (PREREG.md §4):
  <arm>_s<k>/<conf>  one fixed configuration of a supernet (plain, loop, tool, both)
  <arm>_s<k>/EAGER4  Bayesian averaging over the four configurations at every position. Equal prior; each weight
                     is proportional to the configuration's probability of every state revealed so far (bma()).
  <arm>_s<k>/LAZY4   the tool configuration until the repairing tool's first contradiction (tasks6.contra_count
                     >= 1 at t, known from the token at t), EAGER4 from there on. Its weights then cover the whole
                     history, so the other configurations are run over the whole sequence once triggered.
  <arm>_s<k>/EAGER2, /LAZY2   the same over {plain, tool}
  <arm>_s<k>/ORACLE4 per sequence, the configuration with the lowest summed excess. It uses the hidden states, so
                     it is a reference, not a system.
  TEAM_s<k>          LAZY over the separately trained {P64_s<k>, TX_s<k>}, TX_s<k> as the default; TEAMEAGER_s<k>
  SEED_s<k>          LAZY over {TX_s<k>, TX_s<(k+1) mod 3>}, TX_s<k> as the default; SEEDEAGER_s<k>
Diagnostics: LAZY4's mean posterior weight of each configuration at triggered positions from t = 3, by set and kind;
the share of sequences and of positions triggered (a property of the sequence, the same for every system).
Costs: wall time of each configuration's or model's forward pass over each set, and of the tool's record."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model9  # noqa: E402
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
        _, _, _, bad = tasks4b.record(info)
        t0 = time.time(); R2 = tasks6.record6(info, 2); tsec = time.time() - t0
        cnt = tasks6.contra_count(R2[1])
        out[sn] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad, "obs": info["obs"],
                   "trig": cnt >= 1, "rec": R2[:3], "tool_sec": tsec}
    return out


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def summarise(p, ds):
    xs, kind, bad = ds["xs"], ds["kind"], ds["bad"]
    ex = nll(p, xs) - nll(ds["orc"], xs); acc = p.argmax(-1) == xs
    r = {"excess": float(ex.mean()), "acc": float(acc.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean()); r["acc_" + n] = float(acc[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]
            r[n + "_before"] = mean_or_none(e[~b]); r[n + "_after"] = mean_or_none(e[b])
            r[n + "_share_after"] = float(b.mean())
    return r


def bma(ps, ds):
    """Posterior-weighted mixture. The weight of predictor c at t is proportional to the product of its
    probabilities of the states revealed before t (x_s with obs[s], s < t: the states the tokens up to t show)."""
    ll = -np.stack([nll(p, ds["xs"]) for p in ps])                   # (C, B, T)
    ev = np.where(ds["obs"][None], ll, 0.0)
    cum = np.cumsum(ev, -1) - ev
    w = np.exp(cum - cum.max(0, keepdims=True)); w /= w.sum(0, keepdims=True)
    return np.einsum("cbt,cbtk->btk", w, np.stack(ps)), w


def lazy(default, ps, ds):
    q, w = bma(ps, ds)
    return np.where(ds["trig"][..., None], q, default), w


def oracle_select(ps, ds):
    tot = np.stack([(nll(p, ds["xs"]) - nll(ds["orc"], ds["xs"])).sum(-1) for p in ps])   # (C, B)
    best = tot.argmin(0)
    return np.stack(ps)[best, np.arange(len(best))], best


def softmax(lg):
    lg = lg.astype(np.float64); lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg)
    return e / e.sum(-1, keepdims=True)


def run(fwd, n):
    ps = []; t0 = time.time()
    for i in range(0, n, 500):
        ps.append(softmax(fwd(slice(i, i + 500))))
    return np.concatenate(ps), time.time() - t0


def load(path):
    z = np.load(path); meta = json.loads(str(z["meta"]))
    if meta["kind"] == "P":
        P = model.init_params(56, meta["D"], meta["L"], 7, 0, H=meta.get("H", 4)); base = None; extra = []
    elif meta["kind"] == "SUPER":
        P = model.init_params(56, meta["D"], meta["L"], 7, 0); base, extra = model9.make(meta["D"])
    else:
        assert meta.get("tool") == "repair" and int(meta.get("ctx_dim", 2)) == 2
        P = model.init_params(56, meta["D"], meta["L"], 7, 0); base, extra = model6.make_cfg(meta["D"], 2)
    allp = model.base_params(P) + extra
    assert len(allp) == len([f for f in z.files if f != "meta"])
    for i, p in enumerate(allp):
        assert p.v.shape == z[f"p{i}"].shape
        p.v = z[f"p{i}"]
    return meta, P, base, int(sum(p.v.size for p in allp))


def predict(meta, P, base, ds, conf=None):
    F, ctx, flag = ds["rec"]; tok = ds["tok"]
    if meta["kind"] == "P":
        f = lambda sl: model.forward(P, tok[sl], None).v
    elif meta["kind"] == "SUPER":
        f = lambda sl: model9.forward(P, tok[sl], base, F[sl], ctx[sl], flag[sl], conf).v
    else:
        f = lambda sl: model4b.forward(P, tok[sl], base, F[sl], ctx[sl], flag[sl])[0].v
    return run(f, len(tok))


if __name__ == "__main__":
    OUT = sys.argv[1]
    SPECS = dict(x.split("=", 1) for x in sys.argv[2].split(","))
    sets = make_sets()
    res = {"sets": {sn: {"share_seq_triggered": float(ds["trig"].any(1).mean()),
                         "share_pos_triggered": float(ds["trig"].mean()), "tool_sec": ds["tool_sec"]}
                    for sn, ds in sets.items()}}
    preds = {}
    for name, path in SPECS.items():
        meta, P, base, npar = load(path)
        r = {"kind": meta["kind"], "arm": meta.get("arm"), "params": npar,
             "train_sec_logged": (meta.get("log") or [{}])[-1].get("sec")}
        confs = range(model9.NC) if meta["kind"] == "SUPER" else (None,)
        for sn, ds in sets.items():
            for c in confs:
                p, sec = predict(meta, P, base, ds, c)
                key = name if c is None else f"{name}/{model9.CNAMES[c]}"
                preds[(key, sn)] = p
                res.setdefault(key, {"kind": meta["kind"], "arm": meta.get("arm"), "params": npar,
                                     "train_sec_logged": r["train_sec_logged"]})
                res[key][sn] = summarise(p, ds); res[key][sn]["net_sec"] = sec
        print(name, npar, flush=True)
    for name in SPECS:
        if not name.startswith(("S_", "SO_")):
            continue
        for sn, ds in sets.items():
            ps = [preds[(f"{name}/{c}", sn)] for c in model9.CNAMES]
            sysd = {}
            sysd["EAGER4"], _ = bma(ps, ds)
            sysd["LAZY4"], w = lazy(ps[2], ps, ds)
            sysd["EAGER2"], _ = bma([ps[0], ps[2]], ds)
            sysd["LAZY2"], _ = lazy(ps[2], [ps[0], ps[2]], ds)
            sysd["ORACLE4"], best = oracle_select(ps, ds)
            for k, p in sysd.items():
                res.setdefault(f"{name}/{k}", {})[sn] = summarise(p, ds)
            res[f"{name}/ORACLE4"][sn]["chosen_share"] = {c: float((best == i).mean())
                                                          for i, c in enumerate(model9.CNAMES)}
            m = ds["trig"].copy(); m[:, :3] = False
            wd = {"all": {c: mean_or_none(w[i][m]) for i, c in enumerate(model9.CNAMES)}}
            for kd in np.unique(ds["kind"]):
                mk = m & (ds["kind"] == kd)[:, None]
                wd[NAMES[int(kd)]] = {c: mean_or_none(w[i][mk]) for i, c in enumerate(model9.CNAMES)}
            res[f"{name}/LAZY4"][sn]["weights_triggered"] = wd
    for s in (0, 1, 2):
        tx, p64, tx2 = f"TX_s{s}", f"P64_s{s}", f"TX_s{(s + 1) % 3}"
        if tx not in SPECS:
            continue
        for sn, ds in sets.items():
            if p64 in SPECS:
                pair = [preds[(p64, sn)], preds[(tx, sn)]]
                res.setdefault(f"TEAM_s{s}", {})[sn] = summarise(lazy(pair[1], pair, ds)[0], ds)
                res.setdefault(f"TEAMEAGER_s{s}", {})[sn] = summarise(bma(pair, ds)[0], ds)
            if tx2 in SPECS:
                pair = [preds[(tx, sn)], preds[(tx2, sn)]]
                res.setdefault(f"SEED_s{s}", {})[sn] = summarise(lazy(pair[0], pair, ds)[0], ds)
                res.setdefault(f"SEEDEAGER_s{s}", {})[sn] = summarise(bma(pair, ds)[0], ds)
    json.dump(res, open(OUT, "w"), indent=1)

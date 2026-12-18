"""ARC-06 evaluation. python3 -s eval6.py <out.json> <name>=<model.npz>[,<name>=<model.npz>...]
Sets (2000 x 24, p_obs 0.35 each; each scored against the exact oracle for its own mixture):
  ID     tasks4.mix3, seed 921 (ARC-04/05's ID set; oracle4)
  NOVEL  STATIC, HAW, NEG, DBL; seed 951 (ARC-05's NOVEL set). In the grammar, never in training.
  OUT    STATIC, HAW, NEGOFF, QUAD; seed 971 (new). Outside the grammar, never in training for any arm.
  TRI    STATIC, HAW, TRI; seed 981 (new). Outside the grammar; in training for the TXO and TXRO arms (descriptive).
A model's tool comes from its meta: "repair" -> the repairing tool with a record of width meta["ctx_dim"] (2 if
absent); otherwise ARC-04's HAW tool and record (ARC-04b's TS).
Per model and set: excess NLL over the oracle and accuracy over the mixture and by kind; for kinds 2 and up, excess
from t = 3 on before and after the HAW family's first contradiction, and the after positions split by the count of
contradictions of the active family so far (1, 2, 3 or more; tasks6.contra_count, a property of the sequence).
rule3 / rule2: the same model's predictive replaced by the uniform distribution at every position where that count
is at least 3 / 2 (a one-line hand rule: stop trusting after the k-th contradiction)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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
M = 7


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
        R2 = tasks6.record6(info, 2); R3 = tasks6.record6(info, 3)
        out[sn] = {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad,
                   "count": tasks6.contra_count(R2[1]), "HAW": (F, ctx, flag), "repair2": R2[:3], "repair3": R3[:3]}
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
                r[f"{n}_share_{lab}"] = float((b & sel).sum() / max(b.sum(), 1))
    return r


def run(P, cfg, ds, key):
    F, ctx, flag = ds[key]; ps = []
    for i in range(0, len(ds["tok"]), 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, ds["tok"][sl], cfg, F[sl], ctx[sl], flag[sl])[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg); ps.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(ps)


sets = make_sets()
res = {}
for name, path in SPECS:
    z = np.load(path); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    if meta.get("tool") == "repair":
        width = int(meta.get("ctx_dim", 2)); key = f"repair{width}"
        cfg, extra = model6.make_cfg(meta["D"], width)
    else:
        key = "HAW"; cfg, extra = model4b.make_cfg(meta["kind"], meta["D"])
    for i, p in enumerate(ps + extra):
        assert p.v.shape == z[f"p{i}"].shape
        p.v = z[f"p{i}"]
    assert len(ps + extra) == len([f for f in z.files if f != "meta"])
    r = {"kind": meta["kind"], "arm": meta.get("arm"), "record": key}
    for sn, ds in sets.items():
        p = run(P, cfg, ds, key)
        r[sn] = summarise(p, ds)
        for k in (3, 2):
            r[sn][f"rule{k}"] = summarise(np.where((ds["count"] >= k)[..., None], 1.0 / M, p), ds)
    res[name] = r
    print(name, key, " ".join("%s %.4f" % (sn, r[sn]["excess"]) for sn in sets), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

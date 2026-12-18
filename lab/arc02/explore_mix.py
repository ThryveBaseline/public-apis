"""ARC-02 Addendum A (exploratory, written before any ARC-02 evaluation output existed): are differently placed
trained loops complementary, or just more seeds? Test-ID only.
python3 -s explore_mix.py <out.json> <arc02 models dir> <arc01 models dir>"""
import itertools, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model2  # noqa: E402
import ad, model  # noqa: E402

OUT, M2, M1 = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], "/nonexistent", os.path.dirname(os.path.abspath(OUT)), "none"]
import evalarc as E  # noqa: E402

ARMS = {"P4": M1, "R4": M1, "S4": M2, "R40": M2, "R21": M2}; LOOPS = ("R4", "R40", "R21"); SEEDS = (0, 1, 2)


def load(md, name):
    z = np.load(os.path.join(md, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
    for i, p in enumerate(ps):
        p.v = z[f"p{i}"]
    kind = meta.get("kind", "rec" if meta["rec"] else "plain"); cfg = None
    if meta["rec"]:
        cfg = {"s": meta["rec"][0], "d": meta["rec"][1], "alpha": ad.const(z[f"p{len(ps)}"]),
               "beta": ad.const(z[f"p{len(ps) + 1}"]), "gate": None}
    return P, kind, cfg


ds = E.dataset("ID"); pr = {}
for arm, md in ARMS.items():
    for s in SEEDS:
        P, kind, cfg = load(md, f"{arm}_s{s}"); out = []
        for i in range(0, len(ds["tok"]), 500):
            z = model2.forward(P, ds["tok"][i:i + 500], kind, cfg).v.astype(np.float64)
            z = z - z.max(-1, keepdims=True); e = np.exp(z); out.append(e / e.sum(-1, keepdims=True))
        pr[(arm, s)] = np.concatenate(out); print(arm, s, flush=True)
err = {k: E.metrics(v, ds)[1].ravel() for k, v in pr.items()}
exc = lambda p: E.metrics(p, ds)[0]["excess_nll"]  # noqa: E731


def phi(a, b):
    a = a.astype(float); b = b.astype(float); c = np.corrcoef(a, b)[0, 1]
    return float(c)


res = {"single": {f"{a}_s{s}": exc(pr[(a, s)]) for (a, s) in pr}}
res["seed_mix"] = {a: exc(np.mean([pr[(a, s)] for s in SEEDS], 0)) for a in ARMS}
res["seed_phi"] = {a: float(np.mean([phi(err[(a, i)], err[(a, j)]) for i, j in itertools.combinations(SEEDS, 2)])) for a in ARMS}
rot = [[(LOOPS[k], (r + k) % 3) for k in range(3)] for r in range(3)]   # each placement once, each seed once
res["placement_mix"] = [exc(np.mean([pr[x] for x in grp], 0)) for grp in rot]
res["placement_phi"] = float(np.mean([phi(err[x], err[y]) for grp in rot for x, y in itertools.combinations(grp, 2)]))
res["loop_seed_phi_mean"] = float(np.mean([res["seed_phi"][a] for a in LOOPS]))
best = min(LOOPS, key=lambda a: res["seed_mix"][a])
res["M1"] = "held" if res["placement_phi"] < res["loop_seed_phi_mean"] else "failed"
res["M2"] = "held" if np.mean(res["placement_mix"]) < res["seed_mix"][best] else "failed"
res["best_loop_by_seed_mix"] = best
json.dump(res, open(OUT, "w"), indent=1); print(json.dumps({k: res[k] for k in ("seed_mix", "seed_phi", "placement_mix", "placement_phi", "M1", "M2")}, indent=1))

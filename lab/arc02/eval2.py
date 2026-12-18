"""ARC-02 evaluation on ARC-01's test sets (evalarc.py's data and metrics, imported unchanged).
python3 -s eval2.py <out.json> <models dir>:<name>[,<name>...] [<models dir>:<name>...]
Every model is scored as trained. A model trained with the cross-token loop is also scored with its
channel cut (alpha = 0) and with its channel fed from another sequence (rec_shuffled). A model trained with the
same-token loop is also scored with the loop skipped (same@0) and run two or three times (same@2, same@3)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model2  # noqa: E402
import ad, model  # noqa: E402

OUT, SPECS = sys.argv[1], sys.argv[2:]
sys.argv = [sys.argv[0], "/nonexistent", os.path.dirname(os.path.abspath(OUT)), "none"]   # evalarc acts only on e1/e3/e45
import evalarc as E  # noqa: E402


def load(md, name):
    z = np.load(os.path.join(md, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0)
    ps = model.base_params(P)
    for i, p in enumerate(ps):
        p.v = z[f"p{i}"]
    kind = meta.get("kind", "rec" if meta["rec"] else "plain")
    cfg = None
    if meta["rec"]:
        cfg = {"s": meta["rec"][0], "d": meta["rec"][1], "alpha": ad.const(z[f"p{len(ps)}"]),
               "beta": ad.const(z[f"p{len(ps) + 1}"]), "gate": None}
    return P, kind, cfg, meta


def probs(P, tok, kind, cfg, bs=500):
    out = []
    for i in range(0, len(tok), bs):
        z = model2.forward(P, tok[i:i + bs], kind, cfg).v.astype(np.float64)
        z = z - z.max(-1, keepdims=True); e = np.exp(z); out.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(out)


sets = {st: E.dataset(st) for st in ("ID", "LONG", "SPARSE")}
res = {}
for spec in SPECS:
    md, names = spec.split(":")
    for n in names.split(","):
        P, kind, cfg, meta = load(md, n)
        modes = [kind] + (["rec_cut", "rec_shuffled"] if kind == "rec" else []) + \
            (["same@0", "same@2", "same@3"] if kind == "same" else [])
        for mode in modes:
            key = n if mode == kind else n + "|" + mode
            res[key] = {"kind": kind, "mode": mode, "steps": meta["steps"], "rec": meta["rec"],
                        "train_sec": meta["log"][-1]["sec"] if meta["log"] else None}
            for st, ds in sets.items():
                res[key][st] = E.metrics(probs(P, ds["tok"], mode, cfg), ds)[0]
            print(key, round(res[key]["ID"]["excess_nll"], 4), flush=True)
json.dump(res, open(OUT, "w"), indent=1)

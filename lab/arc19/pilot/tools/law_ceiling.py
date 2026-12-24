"""scratch pre-study (nothing registered): on the shared-window cells of ARC-18's 36 one-input datasets (all seen now),
how well does a straight line in a transformed input g(x; c) extrapolate, for a menu of law families and dials?
  python3 -s -B law_ceiling.py <repo lab dir> <results/one> <data/one> <out dir> [workers]
Uses the frozen harness and the frozen learner's straight-line fit, read only. Writes one json per dataset."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
LAB = sys.argv[1]; sys.path.insert(0, os.path.join(LAB, "arc18")); sys.path.insert(1, os.path.join(LAB, "arc17"))
import fleet18 as F
import real17 as R

def fams():
    out = [("line", None, lambda u: u - 1.0)]
    for c in (0.03, 0.06, 0.1, 0.2, 0.4, 0.8):
        out.append(("sat", c, lambda u, c=c: -np.exp(-u / c))); out.append(("mm", c, lambda u, c=c: u / (u + c) - 1.0))
    for c in (0.25, 0.5, 0.75, 1.5, 2.0, 3.0):
        out.append(("pow", c, lambda u, c=c: u ** c - 1.0))
    for c in (0.01, 0.03, 0.1, 0.3):
        out.append(("log", c, lambda u, c=c: np.log(u + c) - math.log(1 + c)))
    for m in (0.1, 0.25, 0.5):
        for s in (0.05, 0.1, 0.2):
            out.append(("logis", (m, s), lambda u, m=m, s=s: 1.0 / (1.0 + np.exp(-(u - m) / s)) - 1.0))
    for c in (0.3, 0.6, 1.0):
        out.append(("exp", c, lambda u, c=c: np.exp(u / c) - math.exp(1 / c)))
    return out

def one(args):
    c, res, data, out = args; name = c["package"] + "/" + c["item"]; path = os.path.join(data, f"{c['package']}__{c['item']}.csv"); t0 = time.time()
    subj = R.load(path, c["id"], c["x"], c["y"]); N, keep = R.plan(subj)
    Xtr, ytr, Xte, yte, ok, logx = R.fleet(subj, keep, N, "shared", np.random.default_rng([1, False]))
    lo, hi = R.FL.BOX; U = np.clip((Xtr - lo) / (hi - lo), 0, 1); Ue = np.clip((Xte - lo) / (hi - lo), 0, 1); order, order_te = Xtr[..., 0], Xte[..., 0]
    Gs, Ges = F.drift(order, order_te, (1, 2)); rec = {"dataset": name, "N": N, "subjects": len(keep), "held_out": int(ok.sum()), "u_window_max": float(U.max()), "u_test_max": float(Ue[ok].max()), "y_test_sd": float(np.nanstd(np.where(ok, yte, np.nan))), "laws": []}
    for fam, dial, g in fams():
        try:
            cand, A, Ae, logs = F.kinds(g(U), g(Ue), combined=False, additive=False, curves=False); Z, Ze, Oms = F.reduce(*cand[0][1:])
            p = F.straight(Z, A, Gs, ytr); pred = F.evaluate(p, Z, A, Gs, ytr, Ze, Ae, Ges)[1]; e = np.where(ok, pred - yte, np.nan)
            rec["laws"].append({"family": fam, "dial": dial, "J": float(p["J"]), "rmse": float(np.sqrt(np.nanmean(e ** 2))), "median": float(np.nanmedian(np.abs(e)))})
        except Exception as ex:
            rec["laws"].append({"family": fam, "dial": dial, "error": repr(ex)[:120]})
    d = json.load(open(os.path.join(res, "real", c["result"]))); sc = [x for x in d["cells"] if x["mode"] == "shared"][0]
    rec["saved"] = {f: sc["forms"][f]["rmse"] for f in ("SMOOTH", "MEAN", "MEANF", "ALONE", "LINE", "CV", "T18", "T18line", "T18curve")}; rec["held_out_saved"] = sc["held_out_outside"]; rec["sec"] = round(time.time() - t0, 1)
    json.dump(rec, open(os.path.join(out, c["result"]), "w"), indent=1); print(name, rec["sec"], "s", flush=True)
    return name

if __name__ == "__main__":
    res, data, out = sys.argv[2:5]; w = int(sys.argv[5]) if len(sys.argv) > 5 else 4; os.makedirs(out, exist_ok=True)
    pool = json.load(open(os.path.join(res, "pool.json")))
    with ProcessPoolExecutor(w) as ex:
        list(ex.map(one, [(c, res, data, out) for c in pool["candidates"] if not os.path.exists(os.path.join(out, c["result"]))]))
    print("done")

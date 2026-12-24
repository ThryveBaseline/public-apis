"""ARC-20: for each panel, the error beyond the window of every shape of the menu (the frozen learner's straight-line fit in
g(u), read only, exactly as the ARC-19 pilot's tools/law_ceiling.py computes it) and of the rivals SMOOTH and LINE, which
the pilot took from ARC-18's saved results and which are computed here by the same frozen functions.
  python3 -s -B ceiling20.py <repo lab dir> <dir with pool.json> <data dir> <out dir> [workers]
Writes one json per panel."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
LAB = sys.argv[1]; sys.path.insert(0, os.path.join(LAB, "arc19", "pilot", "tools"))
import law_ceiling as LC
F, R = LC.F, LC.R


def one(args):
    c, data, out = args; name = c["package"] + "/" + c["item"]; path = os.path.join(data, f"{c['package']}__{c['item']}.csv"); t0 = time.time()
    subj = R.load(path, c["id"], c["x"], c["y"]); N, keep = R.plan(subj)
    Xtr, ytr, Xte, yte, ok, logx = R.fleet(subj, keep, N, "shared", np.random.default_rng([1, False]))
    lo, hi = R.FL.BOX; U = np.clip((Xtr - lo) / (hi - lo), 0, 1); Ue = np.clip((Xte - lo) / (hi - lo), 0, 1); order, order_te = Xtr[..., 0], Xte[..., 0]
    Gs, Ges = F.drift(order, order_te, (1, 2)); rmse = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))  # noqa: E731
    rec = {"dataset": name, "N": N, "subjects": len(keep), "held_out": int(ok.sum()), "u_window_max": float(U.max()), "u_test_max": float(Ue[ok].max()), "log_x": logx, "laws": []}
    for fam, dial, g in LC.fams():
        try:
            cand, A, Ae, logs = F.kinds(g(U), g(Ue), combined=False, additive=False, curves=False); Z, Ze, Oms = F.reduce(*cand[0][1:])
            p = F.straight(Z, A, Gs, ytr); pred = F.evaluate(p, Z, A, Gs, ytr, Ze, Ae, Ges)[1]
            rec["laws"].append({"family": fam, "dial": dial, "J": float(p["J"]), "rmse": rmse(pred), "median": float(np.nanmedian(np.abs(np.where(ok, pred - yte, np.nan))))})
        except Exception as ex:
            rec["laws"].append({"family": fam, "dial": dial, "error": repr(ex)[:120]})
    rec["saved"] = {"SMOOTH": rmse(R.smooths(Xtr, ytr, Xte)[0]), "LINE": rmse(R.straight(Xtr, ytr, Xte))}; rec["held_out_saved"] = int(ok.sum()); rec["sec"] = round(time.time() - t0, 1)
    json.dump(rec, open(os.path.join(out, c["result"]), "w"), indent=1); print(name, rec["sec"], "s", flush=True)
    return name


if __name__ == "__main__":
    res, data, out = sys.argv[2:5]; w = int(sys.argv[5]) if len(sys.argv) > 5 else 4; os.makedirs(out, exist_ok=True)
    pool = json.load(open(os.path.join(res, "pool.json")))
    with ProcessPoolExecutor(w) as ex:
        list(ex.map(one, [(c, data, out) for c in pool["candidates"] if not os.path.exists(os.path.join(out, c["result"]))]))
    print("done")

"""ARC-19 pilot, post-hoc 2: rules that use no reader, on the same start-of-series cells of the 36 datasets.
 (a) Classical forecasting rivals, each subject from its own window: NAIVE (its last known value), DRIFT (its own
     straight line through the window), DAMPED (that line with a slope that dies away with distance; one rate for the
     fleet, chosen by fitting the first three window points and predicting the rest of the window), and DAMPEDP (the
     same with each subject's slope shrunk towards the fleet's mean slope).
 (b) The inputs of FORWARD: for each of the menu's 35 shapes, the frozen learner's straight-line fit (read only) on each
     subject's first three window points, and its error on the rest of the window.
  python3 -s -B forward19.py <repo lab dir> <results/one> <data/one> <out dir> [workers]
Writes one json per dataset. The errors beyond the window of the 35 shapes are not recomputed here except the line's,
as a check; the reading script takes them from ../ceiling/."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import law_ceiling as LC
F, R = LC.F, LC.R
TAUS = (0.0, 0.03, 0.06, 0.1, 0.2, 0.4, 0.8, float("inf")); N0 = 3


def lines(u, y):
    """each subject's least-squares line: intercept, slope, and the slope's squared standard error"""
    um = u.mean(1, keepdims=True); ym = y.mean(1, keepdims=True); sxx = ((u - um) ** 2).sum(1); ok = sxx > 0
    b = np.where(ok, ((u - um) * (y - ym)).sum(1) / np.where(ok, sxx, 1.0), 0.0); a = ym[:, 0] - b * um[:, 0]
    res = y - a[:, None] - b[:, None] * u; dof = max(u.shape[1] - 2, 1); se2 = np.where(ok, (res ** 2).sum(1) / dof / np.where(ok, sxx, 1.0), 0.0)
    return a, b, se2


def shrink(b, se2):
    v = float(b.var()); w = max(0.0, 1.0 - float(se2.mean()) / v) if v > 0 else 0.0
    return b.mean() + w * (b - b.mean()), w


def damped(a, b, uend, ue, tau):
    lvl = a + b * uend; d = np.maximum(ue - uend[:, None], 0.0)
    if tau == 0.0:
        return np.repeat(lvl[:, None], ue.shape[1], 1)
    if math.isinf(tau):
        return lvl[:, None] + b[:, None] * d
    return lvl[:, None] + b[:, None] * tau * (1.0 - np.exp(-d / tau))


def one(args):
    c, res, data, out = args; name = c["package"] + "/" + c["item"]; path = os.path.join(data, f"{c['package']}__{c['item']}.csv"); t0 = time.time()
    subj = R.load(path, c["id"], c["x"], c["y"]); N, keep = R.plan(subj)
    Xtr, ytr, Xte, yte, ok, logx = R.fleet(subj, keep, N, "shared", np.random.default_rng([1, False]))
    lo, hi = R.FL.BOX; U = np.clip((Xtr - lo) / (hi - lo), 0, 1); Ue = np.clip((Xte - lo) / (hi - lo), 0, 1); order, order_te = Xtr[..., 0], Xte[..., 0]
    u, ue = U[..., 0], Ue[..., 0]; rmse = lambda pred: float(np.sqrt(np.nanmean(np.where(ok, pred - yte, np.nan) ** 2)))  # noqa: E731
    rec = {"dataset": name, "N": N, "subjects": len(keep), "held_out": int(ok.sum()), "sorted_windows": bool(np.all(np.diff(u, axis=1) >= 0)), "classical": {}, "forward": []}
    # (a) classical rivals
    last = np.argmax(u, axis=1); uend = u[np.arange(len(u)), last]; rec["classical"]["NAIVE"] = rmse(np.repeat(ytr[np.arange(len(u)), last][:, None], ue.shape[1], 1))
    a, b, se2 = lines(u, ytr); bs, w = shrink(b, se2); asr = ytr.mean(1) - bs * u.mean(1)
    rec["classical"]["DRIFT"] = rmse(damped(a, b, uend, ue, float("inf")))
    a0, b0, se0 = lines(u[:, :N0], ytr[:, :N0]); bs0, w0 = shrink(b0, se0); as0 = ytr[:, :N0].mean(1) - bs0 * u[:, :N0].mean(1); u0end = u[:, N0 - 1]
    val = lambda aa, bb, tau: float(np.mean((damped(aa, bb, u0end, u[:, N0:], tau) - ytr[:, N0:]) ** 2))  # noqa: E731
    for lab, (aa, bb), (aa0, bb0) in (("DAMPED", (a, b), (a0, b0)), ("DAMPEDP", (asr, bs), (as0, bs0))):
        v = [val(aa0, bb0, t) for t in TAUS]; t = TAUS[int(np.argmin(v))]
        rec["classical"][lab] = rmse(damped(aa, bb, uend, ue, t)); rec["classical"][lab + "_rate"] = None if math.isinf(t) else t; rec["classical"][lab + "_inf"] = math.isinf(t)
        rec["classical"][lab + "_by_rate"] = [rmse(damped(aa, bb, uend, ue, t2)) for t2 in TAUS]
    rec["shrink_weight"] = w
    # (b) forward errors of the 35 shapes, from the first three window points
    U0, U1, y0, y1 = U[:, :N0], U[:, N0:], ytr[:, :N0], ytr[:, N0:]; mu0, sd0 = float(y0.mean()), float(y0.std()); Gs0, Gv0 = F.drift(order[:, :N0], order[:, N0:], (1, 2))
    Gs, Ges = F.drift(order, order_te, (1, 2))
    for fam, dial, g in LC.fams():
        row = {"family": fam, "dial": dial}
        try:
            cand, A, Ae, logs = F.kinds(g(U0), g(U1), combined=False, additive=False, curves=False); Z, Ze, Oms = F.reduce(*cand[0][1:]); z0 = (y0 - mu0) / sd0
            p = F.straight(Z, A, Gs0, z0); pred = F.evaluate(p, Z, A, Gs0, z0, Ze, Ae, Gv0)[1] * sd0 + mu0; row["fw_rmse"] = float(np.sqrt(np.mean((pred - y1) ** 2)))
        except Exception as ex:
            row["error"] = repr(ex)[:120]
        if fam == "line":  # check: the full-window line again, to be compared with the saved fit of ../ceiling/
            cand, A, Ae, logs = F.kinds(g(U), g(Ue), combined=False, additive=False, curves=False); Z, Ze, Oms = F.reduce(*cand[0][1:])
            p = F.straight(Z, A, Gs, ytr); row["rmse_check"] = rmse(F.evaluate(p, Z, A, Gs, ytr, Ze, Ae, Ges)[1])
        rec["forward"].append(row)
    rec["sec"] = round(time.time() - t0, 1); json.dump(rec, open(os.path.join(out, c["result"]), "w"), indent=1); print(name, rec["sec"], "s", flush=True)
    return name


if __name__ == "__main__":
    res, data, out = sys.argv[2:5]; w = int(sys.argv[5]) if len(sys.argv) > 5 else 4; os.makedirs(out, exist_ok=True)
    pool = json.load(open(os.path.join(res, "pool.json")))
    with ProcessPoolExecutor(w) as ex:
        list(ex.map(one, [(c, res, data, out) for c in pool["candidates"] if not os.path.exists(os.path.join(out, c["result"]))]))
    print("done")

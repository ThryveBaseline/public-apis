"""ARC-18: a planted check of the instruments before the real data. Not a test of anything new: the surfaces are mine and
the outcome was seen in development.

  python3 -s -B planted18.py <out.json>

Four worlds of 60 subjects with 8 window points and 12 held-out points each, two inputs, a subject's own level and slope,
noise 0.1: a plane; an additive surface; a function of the ratio of the inputs; a function of their product. Two draws
each. The check passes when (a) on the plane the learner keeps the straight line in both draws, (b) on the additive
surface it takes the additive kind, (c) on the ratio it takes f(log(x1/x2)), (d) on the product f(log(x1*x2)), (e) the
tensor-product rival's error is within 0.03 of the learner's on the ratio and the product (it can represent both), and
(f) on the plane no form that holds a plane exactly (OWN, RC, GAMM, T18l, T18) is more than 0.03 behind the best."""
import json
import os
import sys
import time

sys.dont_write_bytecode = True
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real18 as R  # noqa: E402

SURF = {"plane": lambda a, b: 0.8 * a - 0.5 * b, "additive": lambda a, b: np.sin(2 * a) + 0.5 * b ** 2 / 3, "ratio": lambda a, b: 2.0 * np.tanh(2 * (a / b - 1)), "product": lambda a, b: 0.15 * (a * b) ** 1.5}
WANT = {"plane": "line", "additive": "additive", "ratio": "f(log(x1/x2))", "product": "f(log(x1*x2))"}


def world(kind, seed, n=60, N=8, M=12):
    g = np.random.default_rng(seed); X = g.uniform(0.5, 3.0, (n, N + M, 2)); o = np.sort(g.uniform(0, 10, (n, N + M)), 1); lev = g.normal(0, 0.5, (n, 1)); sl = g.normal(0, 0.2, (n, 1))
    y = SURF[kind](X[..., 0], X[..., 1]) + lev + sl * (X[..., 0] - 1.75) + g.normal(0, 0.1, (n, N + M)); idx = np.argsort(g.random((n, N + M)), 1); tr, te = np.sort(idx[:, :N], 1), np.sort(idx[:, N:], 1)
    tk = lambda a, i: np.take_along_axis(a, i, 1); mu, sd = tk(y, tr).mean(), tk(y, tr).std()  # noqa: E731
    return np.take_along_axis(X, tr[..., None], 1), tk(o, tr), (tk(y, tr) - mu) / sd, np.take_along_axis(X, te[..., None], 1), tk(o, te), (tk(y, te) - mu) / sd


def main(out):
    res = {}; t0 = time.time()
    for kind in SURF:
        res[kind] = {}
        for form in ("OWN", "WITHIN", "RC", "ADD", "GAMM", "T18l", "T18a", "T18s", "T18"):
            v, took = [], []
            for seed in (1, 2):
                Xtr, otr, ytr, Xte, ote, yte = world(kind, seed); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, seed); v.append(float(np.sqrt(((p - yte) ** 2).mean()))); took.append(info.get("kind"))
            res[kind][form] = {"rmse": float(np.mean(v)), "took": took}
        print(kind, "  ".join(f"{f} {r['rmse']:.3f}" for f, r in res[kind].items()), "| T18 took", res[kind]["T18"]["took"], flush=True)
    chk = {"a-d the kind taken": all(res[k]["T18"]["took"] == [WANT[k]] * 2 for k in SURF),
           "e the tensor-product rival within 0.03 of the learner on ratio and product": all(res[k]["GAMM"]["rmse"] - res[k]["T18"]["rmse"] <= 0.03 for k in ("ratio", "product")),
           "f every form that holds a plane within 0.03 of the best on the plane": max(res["plane"][f]["rmse"] for f in ("OWN", "RC", "GAMM", "T18l", "T18")) - min(r["rmse"] for r in res["plane"].values()) <= 0.03}
    for k, v in chk.items():
        print("PASS" if v else "FAIL", k)
    json.dump({"worlds": res, "checks": chk, "seconds": round(time.time() - t0, 1)}, open(out, "w"), indent=1)
    return 0 if all(chk.values()) else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))

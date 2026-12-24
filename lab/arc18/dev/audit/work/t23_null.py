"""a null with inputs that are smooth in time: every subject's two inputs and its outcome are independent random walks (nothing to find).
how often does T18 take a kind other than the line, with the inputs as they are and with the control's shuffle?"""
import numpy as np, math, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
reps = int(sys.argv[1]); n, T, N = 20, 20, 8; took = {"T18": [], "T18n": []}; t0 = time.time(); evmax = {"T18": [], "T18n": []}; err = {"T18": [], "T18l": []}
for rep in range(reps):
    g = np.random.default_rng([rep, 23]); X = np.exp(0.15 * np.cumsum(g.normal(0, 1, (n, T, 2)), 1) + g.normal(0, 0.5, (n, 1, 2))); y = g.normal(0, 1, (n, 1)) + 0.3 * np.cumsum(g.normal(0, 1, (n, T)), 1) + g.normal(0, 0.1, (n, T)); t = np.tile(np.arange(T, dtype=float), (n, 1))
    s = g.integers(0, T - N + 1, n); tr = (np.arange(T)[None] >= s[:, None]) & (np.arange(T)[None] < s[:, None] + N); pick = lambda a, m: a[m].reshape((n, -1) + a.shape[2:])
    Xtr, Xte, otr, ote = pick(X, tr), pick(X, ~tr), pick(t, tr), pick(t, ~tr); mu, sd = pick(y, tr).mean(), pick(y, tr).std(); ytr, yte = (pick(y, tr) - mu) / sd, (pick(y, ~tr) - mu) / sd
    for form in ("T18", "T18n"):
        p, info = R.run(form, Xtr, otr, ytr, Xte, ote, 1); took[form].append(info["kind"]); evmax[form].append(max(v for k, v in info["evidence"].items() if k != "line") - info["margin"])
        if form == "T18":
            err["T18"].append(float(np.sqrt(((p - yte) ** 2).mean()))); err["T18l"].append(float(np.sqrt(((R.run("T18l", Xtr, otr, ytr, Xte, ote, 1)[0] - yte) ** 2).mean())))
    print(rep, took["T18"][-1], round(evmax["T18"][-1], 2), "|", took["T18n"][-1], round(evmax["T18n"][-1], 2), f"| {time.time() - t0:.0f}s", flush=True)
for form in took:
    print(form, "took a kind other than the line in", sum(k != "line" for k in took[form]), "of", reps, "fleets; best evidence minus margin: median", round(float(np.median(evmax[form])), 2), "max", round(float(np.max(evmax[form])), 2))
print("where T18 left the line: mean log(T18l error / T18 error)", [round(math.log(b / a), 3) for a, b, k in zip(err["T18"], err["T18l"], took["T18"]) if k != "line"])

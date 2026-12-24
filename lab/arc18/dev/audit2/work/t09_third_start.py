"""a concrete repair for the optimum a candidate's two starts miss: a third start AT the line's fit (the line's variances and a smoothness so
small that the curve starts as the line's own straight line), the highest criterion of the three kept. Evidence and choice with it, from the
coded fits, on the false adoptions found and on one development adoption."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *


def third(tx, y, c2=1e-4):
    used = [0, 0]

    def change(name, p, r, Z, Oms):
        if name == "line":
            return p
        tr = r["tr"]; crit, step, pack, unpack = closures(Z[tr], Oms, tx["A"][tr], [g[tr] for g in tx["Gs"]], y[tr]); pl = r["pl"]; used[1] += 1
        try:
            best = ORIG_CLIMB(crit, step, pack, unpack, (np.array(pl["S"]), max(float(pl["s2"]), F.FLOOR), [max(float(t), 1e-6) for t in pl["ts"]], [c2] * len(Oms)))[0]
        except (np.linalg.LinAlgError, FloatingPointError):
            return p
        used[0] += best[0] > p["J"] + F.MODE
        return as_fit(best) if best[0] > p["J"] else p
    lm = evidence(tx, y, change=change)
    return lm, used


def show(tag, Xtr, otr, ytr, Xte, ote, seed):
    tx = tool_x(Xtr, ytr, Xte, otr, ote, seed); pick, ev = decide(evidence(tx, ytr), tx["margin"]); lm3, used = third(tx, ytr); pick3, ev3 = decide(lm3, tx["margin"]); b = max((v, k) for k, v in ev.items() if k != "line"); b3 = max((v, k) for k, v in ev3.items() if k != "line")
    print(f"{tag}: coded takes {pick} ({b[1]} {b[0]:+.2f}); with the third start takes {pick3} ({b3[1]} {b3[0]:+.2f}; {pick} {ev3.get(pick, 0):+.2f}); the third start ended more than {F.MODE} above the kept fit in {used[0]} of {used[1]} fold fits", flush=True)


Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("grunfeld", "spread", 3); Xc, Xce, who = control(Xtr, Xte, 3); show("FALSE grunfeld spread 3 control", Xc, otr, ytr, Xce, ote, 3)
X6 = cellarrays("grunfeld", "shared", 6); Xc, Xce, who = control(X6[0], X6[3], 6); show("FALSE grunfeld shared 6 control", Xc, X6[1], X6[2], Xce, X6[4], 6)
for inputs, levels in (("level", "normal"), ("level", "outlier")):
    r = next(json.loads(l) for l in open(os.path.join(HERE, "out", f"t05_{inputs}_{levels}.jsonl")) if json.loads(l)["kind"] != "line"); g = np.random.default_rng([r["rep"], r["n"], 5, inputs == "level", levels == "outlier"]); a = null_fleet(g, r["n"], inputs=inputs, levels=levels)
    show(f"FALSE null fleet, inputs {inputs}, levels {levels}, n {r['n']}, rep {r['rep']}", a[0], a[1], a[2], a[3], a[4], 1)
show("TRUE? grunfeld spread 3 own inputs", Xtr, otr, ytr, Xte, ote, 3)
b = cellarrays("grunfeld", "spread", 1); show("grunfeld spread 1 own inputs (line kept as coded)", b[0], b[1], b[2], b[3], b[4], 1)

"""(a) the one control adoption of the rehearsal (Grunfeld, spread, seed 3, additive, 6.60 against 6.55), fold by fold: the line's fit and the
additive kind's fits from its two coded starts, from four more starts, and from the two coded starts driven tight; criterion and evidence of the
left-out subjects under each.
(b) two candidate guards on false and true adoptions, from the coded fits: level-free evidence (the left-out subject's own level given a flat
prior: wl.levelfree), and matched evidence (every kind's mean refitted under the LINE's fitted variances of that fold, its own smoothness kept:
kinds then differ in the mean only, and cannot differ by the optimum their variances found)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *


def matched(tx, y):
    def change(name, p, r, Z, Oms):
        if name == "line":
            return p
        tr = r["tr"]; crit, _, _, _ = closures(Z[tr], Oms, tx["A"][tr], [g[tr] for g in tx["Gs"]], y[tr]); pl = r["pl"]; J, aux = crit((np.array(pl["S"]), pl["s2"], list(pl["ts"]), list(p["c2"])))
        return {"th": aux[3], "S": pl["S"], "s2": pl["s2"], "ts": pl["ts"]}
    return evidence(tx, y, change=change)


def three(tag, Xtr, otr, ytr, Xte, ote, seed, show=None):
    tx = tool_x(Xtr, ytr, Xte, otr, ote, seed); m = tx["margin"]; out = []
    for lab, lm in (("coded", evidence(tx, ytr)), ("level-free", evidence(tx, ytr, ev=levelfree)), ("matched", matched(tx, ytr))):
        pick, ev = decide(lm, m); best = max((v, k) for k, v in ev.items() if k != "line"); out.append(f"{lab}: takes {pick} (best {best[1]} {best[0]:+.2f}" + (f", {show} {ev[show]:+.2f}" if show and show != best[1] else "") + ")")
    print(f"{tag}, margin {m:.2f} | " + " | ".join(out), flush=True)
    return tx


Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("grunfeld", "spread", 3); Xc, Xce, who = control(Xtr, Xte, 3); print("(b) guards"); tx = three("FALSE grunfeld spread 3 control", Xc, otr, ytr, Xce, ote, 3, "additive")
print("(a) Grunfeld spread 3 control, fold by fold (J the criterion; ev the evidence of the fold's left-out subjects)")
A = tx["A"]; k = A.shape[-1]; c = next(c for c in tx["cand"] if c[0] == "additive"); tot = {"coded": 0.0, "line best": 0.0, "add best": 0.0}
for fi, r in enumerate(tx["rec"]):
    tr, te = r["tr"], r["te"]; G = [g[tr] for g in tx["Gs"]]; Ge = [g[te] for g in tx["Gs"]]
    evl = lambda p: float(F.evaluate(p, tx["line"][0][te], A[te], Ge, ytr[te])[0].sum()); eva = lambda p: float(F.evaluate(p, c[1][te], A[te], Ge, ytr[te])[0].sum())  # noqa: E731
    d = lambda p: f"J {p['J']:.2f} noise {math.sqrt(p['s2']):.3f} drift {[round(math.sqrt(t), 3) for t in p['ts']]} levels {math.sqrt(p['S'][0, 0]):.2f} evals {p['iters']}"  # noqa: E731
    pl = r["pl"]; a, b = r["both"]["additive"][:2]; print(f" fold {fi} (left out: subjects {np.where(te)[0].tolist()})"); print(f"   line, coded:                     {d(pl)} ev {evl(pl):+.2f}")
    lalt = [F.fit(tx["line"][0][tr], [], A[tr], G, ytr[tr], start=s) for s in STARTS(k)]; lb = max([pl] + lalt, key=lambda p: p["J"]); print(f"   line, best of five starts:       {d(lb)} ev {evl(lb):+.2f}")
    print(f"   additive, plain start:           {d(a)} ev {eva(a):+.2f}{'   <- kept' if a['J'] > b['J'] else ''}"); print(f"   additive, the line's variances:  {d(b)} ev {eva(b):+.2f}{'' if a['J'] > b['J'] else '   <- kept'}")
    alt = [F.fit(c[1][tr], c[3], A[tr], G, ytr[tr], start=s) for s in STARTS(k)]; ab = max([r["got"]["additive"]] + alt, key=lambda p: p["J"]); print(f"   additive, best of six starts:    {d(ab)} ev {eva(ab):+.2f}")
    kw = dict(cycles=3000, tol=1e-6); plt = F.fit(tx["line"][0][tr], [], A[tr], G, ytr[tr], **kw); at = F.fit(c[1][tr], c[3], A[tr], G, ytr[tr], **kw); bt = F.fit(c[1][tr], c[3], A[tr], G, ytr[tr], start=plt, **kw)
    print(f"   tight: line {d(plt)} ev {evl(plt):+.2f}; additive plain {d(at)} ev {eva(at):+.2f}; additive from the line {d(bt)} ev {eva(bt):+.2f}")
    tot["coded"] += eva(r["got"]["additive"]) - evl(pl); tot["line best"] += eva(r["got"]["additive"]) - evl(lb); tot["add best"] += eva(ab) - evl(lb)
print(f" additive against the line, summed: coded {tot['coded']:+.2f}; additive at the highest criterion of six starts and the line at the highest of five {tot['add best']:+.2f}")
X6 = cellarrays("grunfeld", "shared", 6); Xc, Xce, who = control(X6[0], X6[3], 6); three("FALSE grunfeld shared 6 control", Xc, X6[1], X6[2], Xce, X6[4], 6, "f(x1)")
for inputs, levels, rep, kind in (("level", "normal", None, "f(log(x1/x2))"), ("level", "outlier", None, "f(z1+z2)")):
    import json
    r = next(json.loads(l) for l in open(os.path.join(HERE, "out", f"t05_{inputs}_{levels}.jsonl")) if json.loads(l)["kind"] != "line"); g = np.random.default_rng([r["rep"], r["n"], 5, inputs == "level", levels == "outlier"]); a = null_fleet(g, r["n"], inputs=inputs, levels=levels)
    three(f"FALSE null fleet, inputs {inputs}, levels {levels}, n {r['n']}, rep {r['rep']}", a[0], a[1], a[2], a[3], a[4], 1, r["kind"])
three("TRUE? grunfeld spread 3 own inputs", Xtr, otr, ytr, Xte, ote, 3, "additive")
for seed, kind in ((1, "f(x1)"), (3, "f(z2-z3)")):
    b = cellarrays("gasoline", "spread", seed); three(f"TRUE? gasoline spread {seed} own inputs", b[0], b[1], b[2], b[3], b[4], seed, kind)

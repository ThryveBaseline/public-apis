"""ARC-15 post-hoc 2: was the largest miss a matter of the dial's grid? Not registered.

    python3 -s posthoc2.py <predictions.npz> [stream:mode ...]

For each stream and window mode it replays the INV arm on the first 100 systems, up to and including the first
search, with the registered tool unchanged, and compares the record of that search with the stored one. Around
the search it computes, with the tool's own evidence function and on the same 100 systems:
  - where the families `sin(t*x3)` and `x3*cos(t*x3)` stand in the tool's first screen (which keeps 12 families);
  - the evidence of each member of both families on the tool's own finer grid of the dial;
  - the evidence of both families on a scan of the dial in steps of 0.01,
before anything is adopted and again against the classes held once the search has ended.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE) if os.path.basename(HERE) == "posthoc2" else HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

DEFAULT = ["NOISElo:spread", "NOISElo:shared", "CONST:spread", "NOISEhi:spread"]
SCAN = {"sin(t*x3)": np.round(np.arange(2.90, 3.7001, 0.01), 2), "x3*cos(t*x3)": np.round(np.arange(2.30, 3.1001, 0.01), 2)}
FIRST = 100


def evidence(tool, X, y, den, fam, ts):
    keep, cols = [], []
    for t in ts:
        r = T.vet(fam["make"](float(t)))
        if r is not None:
            keep.append(float(t)); cols.append(r[0](X))
    return np.array(keep), tool.colev(tool.numer(X, y, np.stack(cols, -1)), den)[0]


def replay(Z, meta, fams, ss, sname, mode):
    stream = [s for s in ss if s[0] == sname][0]; nm, kinds, sig, seed = stream; n = meta["n"]; st = B.make(stream, mode, n)
    st = {k: (v[:FIRST] if isinstance(v, np.ndarray) and len(v) == n else v) for k, v in st.items()}
    tool = T.Tool(fams, sig, seed=seed); cap = {}; orig = tool.search
    def wrapped():
        X = np.concatenate([m[0] for m in tool.mem])[-tool.window:]; y = np.concatenate([m[1] for m in tool.mem])[-tool.window:]
        o = tool.classes(X, y); den0 = T.lse(tool.lprior(o)[None] + o["lm"], 1)
        with np.errstate(all="ignore"):
            H = T.design(tool.cols, X)
        pc, col = tool.colev(tool.numer(X, y, H), den0); F = len(tool.fams); nmem = np.array([len(f["members"]) for f in tool.fams])
        score = np.array([pc[tool.fid == f].max() for f in range(F)]); dial = np.where(nmem >= 2)[0]
        score[dial] = np.maximum(score[dial], tool.pooled(np.stack([T.lse(col[:, tool.fid == f], 1) - math.log(nmem[f]) for f in dial], 1)))
        cap.update(X=X, y=y, den0=den0, score=score)
        cap["before"] = {name: evidence(tool, X, y, den0, fam, ts) for name, ts in SCAN.items() for fam in tool.fams if fam["name"] == name}
        cap["grid"] = {name: evidence(tool, X, y, den0, fam, T.fine_thetas(fam)) for name in SCAN for fam in tool.fams if fam["name"] == name}
        orig()
        o = tool.classes(X, y); den1 = T.lse(tool.lprior(o)[None] + o["lm"], 1)
        cap["after"] = {name: evidence(tool, X, y, den1, fam, ts) for name, ts in SCAN.items() for fam in tool.fams if fam["name"] == name}
        cap["grid_after"] = {name: evidence(tool, X, y, den1, fam, T.fine_thetas(fam)) for name in SCAN for fam in tool.fams if fam["name"] == name}
    tool.search = wrapped; T.run(tool, st)
    rec = json.loads(json.dumps(tool.log[0])); old = json.loads(str(Z[f"{sname}_{mode}_INV/log"]))[0]; rec.pop("sec"); old.pop("sec")
    print(f"== {sname} {mode} (noise {sig}): the replayed first search equals the stored one: {rec == old}; threshold {tool.T:.1f}")
    print("   adopted at that search: " + "; ".join(f"{a[1]} -> {list(a[5])[0]} (evidence {a[2]})" for a in rec["adopted"]))
    order = list(np.argsort(-cap["score"])); names = [f["name"] for f in tool.fams]
    for name in SCAN:
        f = names.index(name); print(f"   first screen: {name:14s} place {order.index(f) + 1} of {len(names)} (the screen keeps {tool.short}), score {cap['score'][f]:.1f}")
    for name in SCAN:
        ts, e = cap["grid"][name]; _, e1 = cap["grid_after"][name]; fam = tool.fams[names.index(name)]; lo, hi = SCAN[name][0] - 0.6, SCAN[name][-1] + 0.6; sel = (ts >= lo) & (ts <= hi)
        print(f"   {name}: on the tool's own finer grid, dial: evidence before / after the search")
        print("      " + "  ".join(f"{t:.3f}: {a:.1f} / {b:.1f}" for t, a, b in zip(ts[sel], e[sel], e1[sel])))
        print(f"      the family as the search weighs it before adopting (mean over all {len(ts)} members of the finer grid): {float(T.lse(e, 0) - math.log(len(e))):.1f}")
        for label, key in (("before anything is adopted", "before"), ("against the classes held after the search", "after")):
            ts2, e2 = cap[key][name]; i = int(np.argmax(e2)); above = ts2[e2 >= tool.T]
            rng = f"{above.min():.2f} to {above.max():.2f} ({len(above)} of {len(ts2)} steps)" if len(above) else "nowhere"
            print(f"      scan in steps of 0.01, {label}: highest {e2[i]:.1f} at t = {ts2[i]:.2f}; at or above the threshold: {rng}")
            if key == "before":
                half = ts2[e2 >= e2[i] - 10.0]; print(f"         within 10 of the highest: {half.min():.2f} to {half.max():.2f}")


if __name__ == "__main__":
    Z = np.load(sys.argv[1]); meta = json.loads(str(Z["meta"])); fams, _ = T.build(); ss = B.streams(fams, None, meta["seeds"])
    for item in (sys.argv[2:] or DEFAULT):
        sname, mode = item.split(":")
        if f"{sname}_{mode}_INV/log" in Z.files:
            replay(Z, meta, fams, ss, sname, mode)

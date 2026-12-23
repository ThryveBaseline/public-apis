"""ARC-15 post-hoc 3: does a wider first screen remove the largest miss? Not registered.

    python3 -s posthoc3.py <predictions.npz> <INV or NULL> <families the first screen keeps> [stream] [mode]

Runs one arm of the registered tool on one stream of the registered run (default: noise 0.03, windows spread),
with one setting changed: the number of families the first screen of a search keeps (registered: 12). The tool's
code is not changed; the number is an argument of its constructor. With 12 the script must reproduce the stored
predictions. Scored as the registered analysis scores: share of test points predicted within 0.25 of the clean
value, inside and outside the system's window, on the second half of the stream.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE) if os.path.basename(HERE) == "posthoc3" else HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

TOL = 0.25

if __name__ == "__main__":
    Z = np.load(sys.argv[1]); arm = sys.argv[2]; short = int(sys.argv[3]); sname = sys.argv[4] if len(sys.argv) > 4 else "NOISElo"; mode = sys.argv[5] if len(sys.argv) > 5 else "spread"
    meta = json.loads(str(Z["meta"])); n, M = meta["n"], meta["nte"]; fams, _ = T.build(); ss = B.streams(fams, None, meta["seeds"])
    stream = [s for s in ss if s[0] == sname][0]; nm, kinds, sig, seed = stream; st = B.make(stream, mode, n)
    tool = T.Tool(fams, sig, seed=seed, short=short, **({"null": True} if arm == "NULL" else {})); mu, lp, wad, top = T.run(tool, st)
    key = f"{sname}_{mode}_"; clean = np.concatenate([st["yin"], st["yout"]], 1); half = np.arange(n) >= n // 2; kind = st["kind"]
    print(f"== {sname} {mode}, arm {arm}, the first screen keeps {short} (registered: 12); threshold {tool.T:.1f}")
    print(f"   regenerated stream equals the stored one: {bool(np.array_equal(kind, Z[key + 'ORC/kind'])) and float(np.abs(clean - Z[key + 'ORC/clean']).max()) < 1e-9}")
    print(f"   largest difference from the stored predictions of this arm: {float(np.abs(mu.astype(np.float32) - Z[key + arm + '/mu']).max()):.3g}")
    for rec in tool.log:
        print(f"   search at {rec['at']}: best {rec['best']}; adopted: " + ("; ".join(f"{a[0]} {a[1]} -> {list(a[5])[0]} (evidence {a[2]}, best shuffled {a[3]})" for a in rec["adopted"]) or "nothing") + f"; {rec['sec']} s")
    hit = np.abs(mu - clean) <= TOL; old = {a: np.abs(Z[key + a + "/mu"] - clean) <= TOL for a in ("BASE", "INV", "GIVEN", "NULL") if key + a + "/mu" in Z.files}
    groups = [(nm_, (kind == i) & half) for i, nm_ in enumerate(st["names"])] + [("every system", half)]
    print("   hit rate inside / outside, second half: this run | stored " + ", ".join(old))
    for nm_, sel in groups:
        print(f"     {nm_:14s} systems {int(sel.sum()):3d} | {hit[sel][:, :M].mean():.3f} {hit[sel][:, M:].mean():.3f} | " + " | ".join(f"{a} {h[sel][:, :M].mean():.3f} {h[sel][:, M:].mean():.3f}" for a, h in old.items()))
    print(f"   median over systems of the mean negative log density outside (second half), by kind: " + ", ".join(f"{nm_} {float(np.median(-lp[sel][:, M:].mean(1))):.2f}" for nm_, sel in groups))

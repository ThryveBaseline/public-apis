"""the rival's grid on the one three-input panel at hand: GAMM on Gasoline spread cells with 5 knots an input (as coded) and with 6.
usage: t19_knots_real.py <seed>; t19_knots_real.py sum"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
out = os.path.join(HERE, "out", "t19.jsonl")
if sys.argv[1] == "sum":
    rs = sorted((json.loads(l) for l in open(out)), key=lambda r: r["seed"]); v = [math.log(r["e5"] / r["e6"]) for r in rs]
    for r in rs:
        print(f"gasoline spread {r['seed']}: GAMM error with 5 knots an input {r['e5']:.4f} ({r['t5']:.0f}s, start kept: {r['s5']}), with 6 {r['e6']:.4f} ({r['t6']:.0f}s, {r['s6']}); log(5 knots / 6 knots) = {math.log(r['e5'] / r['e6']):+.4f}")
    print(f"mean over the {len(rs)} spread cells: {sum(v) / len(v):+.4f} (the rehearsal's advantage of T18 over GAMM on this dataset: +0.17)"); sys.exit()
seed = int(sys.argv[1]); Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays("gasoline", "spread", seed); rec = {"seed": seed}
for K in (5, 6):
    R.GK[3] = K; t0 = time.time(); p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); rec[f"e{K}"] = rmse(p, yte, ok); rec[f"t{K}"] = time.time() - t0; rec[f"s{K}"] = info.get("start"); rec[f"c{K}"] = bool(info.get("capped"))
R.GK[3] = 5; open(out, "a").write(json.dumps(rec) + "\n")

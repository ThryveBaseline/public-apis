"""the registered control T18n over more seeds than the registered three: real18.run("T18n", ...) on the cell's arrays, exactly as real18.cell calls it.
Where it leaves the line: the adopted kind's evidence re-read (wl.recheck: best of six starts; tight fits), the level-free evidence, and the README's
reading tested: the most outlying subject's level, the evidence gained by each left-out subject, the fitted spread of levels under the line and under
the adopted kind, and the same control with the outlying subject's level pulled in to the median.
usage: t06_control.py <grunfeld|gasoline> <mode> <first seed> <last seed>; t06_control.py sum"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
if sys.argv[1] == "sum":
    recs = [json.loads(l) for f in sorted(glob.glob(os.path.join(OUT, "t06_*.jsonl"))) for l in open(f)]
    for which in ("grunfeld", "gasoline"):
        for mode in ("spread", "shared"):
            rs = [r for r in recs if r["which"] == which and r["mode"] == mode]; ad = [r for r in rs if r["kind"] != "line"]
            if rs:
                print(f"{which} {mode}: seeds {min(r['seed'] for r in rs)}-{max(r['seed'] for r in rs)}: the control left the line in {len(ad)} of {len(rs)}; best evidence minus margin: median {np.median([r['over'] for r in rs]):+.2f}, max {max(r['over'] for r in rs):+.2f}; within 2 of the margin or over: {sum(r['over'] > -2 for r in rs)}; level-free evidence would leave it in {sum(r['guard_kind'] not in ('line', None) for r in rs)}")
            for r in ad:
                print(f"   seed {r['seed']}: {r['kind']} evidence {r['ev']:+.2f} (margin {r['margin']}); best of six starts {r['re']['best']:+.2f}, tight fits {r['re']['tight']:+.2f}, fold fits with a missed higher optimum {r['re']['missed']} of 8; level-free {r['guard_ev']}")
                print(f"      levels (z about the median): {r['level_z']}; evidence gained by each left-out subject: {r['per_subject']}")
                print(f"      most outlying subject {r['odd']} (z {r['level_z'][r['odd']]:+.2f}); it gained {r['per_subject'][r['odd']]:+.2f}, the others together {sum(r['per_subject']) - r['per_subject'][r['odd']]:+.2f}; spread of levels, whole fleet: line {r['spread_line']:.2f}, {r['kind']} {r['spread_kind']:.2f}; with its level pulled in to the median the control takes {r['pulled_kind']} (best evidence {r['pulled_ev']:+.2f})")
    ad = [r for r in recs if r["kind"] != "line"]; print(f"all: left the line in {len(ad)} of {len(recs)} cells ({100 * len(ad) / max(len(recs), 1):.1f}%); of these, still over the margin at the best of six starts: {sum(r['re']['best'] > r['margin'] for r in ad)}, with tight fits: {sum(r['re']['tight'] > r['margin'] for r in ad)}, with level-free evidence: {sum(r['guard_kind'] not in ('line', None) for r in ad)}")
    sys.exit()
which, mode, s0, s1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); f = open(os.path.join(OUT, f"t06_{which}_{mode}_{s0}.jsonl"), "w"); t0 = time.time()
for seed in range(s0, s1 + 1):
    Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed); p, info, guard = hooked(lambda: R.run("T18n", Xtr, otr, ytr, Xte, ote, seed)); best = max((v, k) for k, v in info["evidence"].items() if k != "line")
    gk = None if guard is None else (lambda b: b[1] if b[0] > info["margin"] else "line")(max((v, k) for k, v in guard.items() if k != "line"))
    rec = dict(which=which, mode=mode, seed=seed, kind=info["kind"], ev=best[0], over=round(best[0] - info["margin"], 2), margin=info["margin"], guard_kind=gk, guard_ev=None if guard is None else guard.get(info["kind"]), moved=info["line_moved_in_folds"], failed=info["failed"])
    if info["kind"] != "line":
        Xc, Xce, who = control(Xtr, Xte, seed); tx = tool_x(Xc, ytr, Xce, otr, ote, seed); pick, evd = decide(evidence(tx, ytr), tx["margin"]); assert pick == info["kind"] and evd == info["evidence"]
        rec["re"], per = recheck(tx, ytr, info["kind"]); lev = ytr.mean(1); z = (lev - np.median(lev)) / lev.std(); odd = int(np.abs(z).argmax()); rec.update(per_subject=np.round(per, 2).tolist(), level_z=np.round(z, 2).tolist(), odd=odd, level_raw=np.round(lev, 2).tolist())
        rec["spread_kind"] = info["spread"][0]; rec["spread_line"] = F.tool(Xc, ytr, Xce, otr, ote, seed, only="line")[1]["spread"][0]
        y2 = ytr.copy(); y2[odd] -= lev[odd] - np.median(lev); y2 = (y2 - y2.mean()) / y2.std(); i2 = F.tool(Xc, y2, Xce, otr, ote, seed)[1]; rec["pulled_kind"] = i2["kind"]; rec["pulled_ev"] = max(v for k, v in i2["evidence"].items() if k != "line")
    f.write(json.dumps(rec) + "\n"); f.flush(); print(f"{which} {mode} {seed}: {info['kind']} best {best[1]} {best[0]:+.2f} margin {info['margin']} moved {info['line_moved_in_folds']} | level-free {gk} | {rec.get('re', '')} | {time.time() - t0:.0f}s", flush=True)

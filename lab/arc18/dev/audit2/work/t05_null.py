"""false adoption on fleets where the inputs carry no information about the outcome (wl.null_fleet: own level, own random walk in time, noise;
two positive inputs; windows of 8 from 20 occasions). For each fleet fleet18.tool as coded; where it leaves the line: the held-out error
against the line's (log ratio, above 0 = the adopted kind is better), and the adopted kind's evidence re-read three ways (wl.recheck).
Also the decision the same fits would give with level-free evidence (wl.levelfree), as a candidate guard.
usage: t05_null.py <inputs smooth|level> <levels normal|outlier> <reps for 10> <reps for 20> <reps for 50>; t05_null.py sum"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
if sys.argv[1] == "sum":
    recs = [json.loads(l) for f in sorted(glob.glob(os.path.join(OUT, "t05_*.jsonl"))) for l in open(f)]; tot = {}
    for inputs in ("smooth", "level"):
        for levels in ("normal", "outlier"):
            for n in (10, 20, 50):
                rs = [r for r in recs if (r["inputs"], r["levels"], r["n"]) == (inputs, levels, n)]; ad = [r for r in rs if r["kind"] != "line"]; gd = [r for r in rs if r["guard_kind"] not in ("line", None)]
                for key in ((n,), ("all",)):
                    t = tot.setdefault(key[0], [0, 0, 0, 0]); t[0] += len(rs); t[1] += len(ad); t[2] += len(gd); t[3] += sum(r["over"] > -2 for r in rs)
                print(f"inputs {inputs:<6} levels {levels:<7} n {n:>2}: left the line in {len(ad)} of {len(rs)}; best evidence minus margin: median {np.median([r['over'] for r in rs]):+.2f}, max {max(r['over'] for r in rs):+.2f}; level-free evidence would leave it in {len(gd)}" + ("" if not ad else " | adopted: " + "; ".join(f"{r['kind']} ev {r['ev']:+.2f} (best-of-starts {r['re']['best']:+.2f}, tight {r['re']['tight']:+.2f}, level-free {r['guard_ev']}) log error ratio {r['logratio']:+.3f}" for r in ad)))
    for key, t in tot.items():
        print(f"n {key}: T18 left the line in {t[1]} of {t[0]} null fleets ({100 * t[1] / max(t[0], 1):.1f}%); within 2 of the margin or over in {t[3]}; with level-free evidence {t[2]}")
    ad = [r for r in recs if r["kind"] != "line"]
    if ad:
        print(f"adoptions {len(ad)}: mean log(line's error / adopted kind's error) {np.mean([r['logratio'] for r in ad]):+.3f}, range {min(r['logratio'] for r in ad):+.3f} to {max(r['logratio'] for r in ad):+.3f}; still over the margin with line and kind at the best of six starts: {sum(r['re']['best'] > r['margin'] for r in ad)}; with tight fits: {sum(r['re']['tight'] > r['margin'] for r in ad)}")
    sys.exit()
inputs, levels = sys.argv[1], sys.argv[2]; reps = dict(zip((10, 20, 50), map(int, sys.argv[3:6]))); f = open(os.path.join(OUT, f"t05_{inputs}_{levels}.jsonl"), "w"); t0 = time.time()
for n, R_ in reps.items():
    for rep in range(R_):
        g = np.random.default_rng([rep, n, 5, inputs == "level", levels == "outlier"]); Xtr, otr, ytr, Xte, ote, yte = null_fleet(g, n, inputs=inputs, levels=levels)
        try:
            p, info, guard = hooked(lambda: F.tool(Xtr, ytr, Xte, otr, ote, 1))
        except Exception as ex:
            print("FAILED", n, rep, repr(ex)); continue
        best = max((v, k) for k, v in info["evidence"].items() if k != "line"); gk = None if guard is None else (lambda b: b[1] if b[0] > info["margin"] else "line")(max((v, k) for k, v in guard.items() if k != "line"))
        rec = dict(inputs=inputs, levels=levels, n=n, rep=rep, kind=info["kind"], ev=best[0], over=round(best[0] - info["margin"], 2), margin=info["margin"], guard_kind=gk, guard_ev=None if guard is None else guard.get(info["kind"]), failed=info["failed"], moved=info["line_moved_in_folds"])
        if info["kind"] != "line":
            pl, _ = F.tool(Xtr, ytr, Xte, otr, ote, 1, only="line"); rec["logratio"] = round(math.log(rmse(pl, yte) / rmse(p, yte)), 4); rec["re"], per = recheck(tool_x(Xtr, ytr, Xte, otr, ote, 1), ytr, info["kind"]); lev = ytr.mean(1); rec["per_subject"] = np.round(per, 2).tolist(); rec["level_z"] = np.round((lev - np.median(lev)) / lev.std(), 2).tolist()
        f.write(json.dumps(rec) + "\n"); f.flush()
        print(f"{inputs} {levels} n {n} rep {rep}: {info['kind']} best {best[1]} {best[0]:+.2f} margin {info['margin']} | level-free {gk} | {rec.get('re', '')} {rec.get('logratio', '')} | {time.time() - t0:.0f}s", flush=True)

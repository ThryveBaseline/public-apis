"""ARC-17: descriptive tables from the outputs of the registered run. Written after the outcome was seen.

    python3 -s -B summary17.py results > results/summary17.txt

It reads only the committed outputs (results/pool.json, results/real/*.json, results/syn/*.json, results/analysis17.json)
and fits nothing. Nothing printed here is a registered expectation: these are readings of the registered table, chosen
after seeing it, and the results text says so wherever it quotes one. Section A recomputes the registered means by a
separate route as a check on analyse17.py."""
import json
import math
import os
import sys

import numpy as np

CLASSIC = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"]
RIVALS = CLASSIC + ["CV", "BESTC", "CVALL", "OLD", "TOOLC", "FALLBACK"]


def err(c, f):
    F = c["forms"]
    if f == "BESTC":
        v = [F[x]["rmse"] for x in CLASSIC if F[x]["rmse"] is not None]
        return min(v) if v else None
    if f == "FALLBACK":
        return None if F["TOOL"]["rmse"] is None else (F["TOOL"]["rmse"] if F["TOOL"]["terms"] else F["CV"]["rmse"])
    return F[f]["rmse"]


def adv(cells, num, den="TOOL"):
    v = [math.log(err(c, num) / err(c, den)) for c in cells if err(c, num) is not None and err(c, den) is not None]
    return sum(v) / len(v) if v else None


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else float("nan")


def main(res):
    pool = json.load(open(os.path.join(res, "pool.json"))); an = json.load(open(os.path.join(res, "analysis17.json")))
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in pool["candidates"] if r["status"] == "in"]
    sp = lambda d: [c for c in d["cells"] if c["mode"] == "spread"]
    A = {R: [adv(sp(d), R) for r, d in data] for R in RIVALS}; names = [d["dataset"] for r, d in data]; D = len(data)

    print("A. The registered means, recomputed here from the result files (spread cells)")
    worst = 0.0
    for R in RIVALS:
        m = mean(A[R]); worst = max(worst, abs(m - an["spread"][R]["mean"]))
    print(f"   {len(RIVALS)} means over {D} datasets; largest difference from analysis17.json: {worst:.1e}")

    print("\nB. How much each mean rests on single datasets and on one chooser's list (advantage of the tool, spread cells)")
    print(f"   {'rival':<9}{'mean':>8}{'median':>8}   {'mean with one dataset left out: lowest, highest (the dataset left out)':<74}   by chooser's list c1, c2, c3   with one list left out")
    for R in ("SMOOTH", "CV", "BESTC", "MEAN", "SCALE", "CVALL", "ALONE", "OLD"):
        v = A[R]; tot = sum(v); loo = [((tot - x) / (D - 1), n) for x, n in zip(v, names)]; lo, hi = min(loo), max(loo)
        by = {k: [x for x, (r, d) in zip(v, data) if r["chooser"] == k] for k in ("c1", "c2", "c3")}
        out = {k: mean([x for x, (r, d) in zip(v, data) if r["chooser"] != k]) for k in ("c1", "c2", "c3")}
        print(f"   {R:<9}{mean(v):>+8.3f}{float(np.median(v)):>+8.3f}   {lo[0]:>+.3f} ({lo[1]}), {hi[0]:>+.3f} ({hi[1]})".ljust(104)
              + "   " + ", ".join(f"{mean(by[k]):+.3f} ({len(by[k])})" for k in by) + "   " + ", ".join(f"{out[k]:+.3f}" for k in out))
    cvm = mean(A["CV"]); flips = [n for x, n in zip(A["CV"], names) if ((sum(A["CV"]) - x) / (D - 1) < -0.15) != (cvm < -0.15)]
    print(f"   against CV the mean is {cvm:+.4f}; the registered line is -0.15. Leaving out one dataset puts the mean on the other side of that line for {len(flips)} of {D} datasets: {', '.join(flips) if flips else 'none'}")
    sm = mean(A["SMOOTH"]); flips = [n for x, n in zip(A["SMOOTH"], names) if ((sum(A["SMOOTH"]) - x) / (D - 1) < -0.15) != (sm < -0.15)]
    print(f"   against SMOOTH the mean is {sm:+.4f}. Leaving out one dataset does so for {len(flips)} of {D}: {', '.join(flips) if flips else 'none'}")

    print("\nC. By what the tool did (datasets grouped by the number of spread cells in which TOOL adopted a term)")
    nad = [sum(bool(c["forms"]["TOOL"]["terms"]) for c in sp(d)) for r, d in data]
    print(f"   {'adopted in':<14}{'datasets':>9}" + "".join(f"{R:>9}" for R in ("ALONE", "SMOOTH", "CV", "BESTC", "OLD")))
    for lab, test in (("no cell", lambda k: k == 0), ("some cells", lambda k: 0 < k < 3), ("every cell", lambda k: k == 3)):
        idx = [i for i, k in enumerate(nad) if test(k)]
        print(f"   {lab:<14}{len(idx):>9}" + "".join(f"{mean([A[R][i] for i in idx]):>+9.3f}" for R in ("ALONE", "SMOOTH", "CV", "BESTC", "OLD")))
    allsp = [(d, c) for r, d in data for c in sp(d)]
    for lab, test in (("cells where TOOL adopted nothing", lambda c: not c["forms"]["TOOL"]["terms"]), ("cells where TOOL adopted a term", lambda c: bool(c["forms"]["TOOL"]["terms"]))):
        cs = [c for d, c in allsp if test(c)]
        print(f"   {lab}: {len(cs)}; mean over cells of log(rival's error / TOOL's): " + ", ".join(f"{R} {mean([math.log(err(c, R) / err(c, 'TOOL')) for c in cs]):+.3f}" for R in ("ALONE", "SMOOTH", "CV", "BESTC")))

    print("\nD. The classical chooser (CV) in spread cells")
    for lab, test in (("more than 16 observations per subject", lambda d: d["obs_median"] > 16), ("16 or fewer", lambda d: d["obs_median"] <= 16)):
        ds = [d for r, d in data if test(d)]; cs = [c for d in ds for c in sp(d)]; per = sum(c["forms"]["CV"]["picked"] in ("ALONE", "LINE") for c in cs)
        loss = [adv(sp(d), "CV", "BESTC") for d in ds]
        print(f"   {lab}: {len(ds)} datasets, {len(cs)} cells; CV took a per-subject form (ALONE or LINE) in {per}; its loss against BESTC: mean {mean(loss):+.3f}, median {float(np.median(loss)):+.3f}, above +0.10 in {sum(x > 0.10 for x in loss)}")
    loss = sorted(((adv(sp(d), "CV", "BESTC"), d["dataset"], d["obs_median"], [c["forms"]["CV"]["picked"] for c in sp(d)]) for r, d in data), reverse=True)
    for x, n, o, pk in loss[:6]:
        print(f"      largest losses: {n} ({o:.0f} observations per subject) {x:+.3f}, took {' | '.join(pk)}")
    print(f"   datasets where CV's error equals BESTC's in every spread cell: {sum(abs(x) < 1e-9 for x, n, o, pk in loss)} of {D}")

    print("\nE. CVALL against CV, the datasets where they differ (log(CV's error / CVALL's error), spread cells)")
    for r, d in data:
        x = adv(sp(d), "CV", "CVALL")
        if abs(x) > 1e-6:
            print(f"   {d['dataset']:<34}{x:>+8.3f}   CV took {' | '.join(c['forms']['CV']['picked'] for c in sp(d))}; CVALL took {' | '.join(c['forms']['CVALL']['picked'] for c in sp(d))}")
    x = [adv(sp(d), "CV", "CVALL") for r, d in data]; big = max(range(D), key=lambda i: x[i])
    print(f"   mean {mean(x):+.3f}; without {names[big]}: {(sum(x) - x[big]) / (D - 1):+.3f}")

    print("\nF. Cells in which the shuffled control adopted a term")
    for r, d in data:
        for c in d["cells"]:
            if c["forms"]["NULLT"]["terms"]:
                print(f"   {d['dataset']} {c['mode']} {c['seed']}: {c['subjects']} subjects; control {' ; '.join(t['name'] for t in c['forms']['NULLT']['terms'])} (evidence {', '.join(str(t['evidence']) for t in c['forms']['NULLT']['terms'])}); "
                      f"error with it {c['forms']['NULLT']['rmse']:.3f}, each subject alone {c['forms']['ALONE']['rmse']:.3f}; TOOL adopted {' ; '.join(t['name'] for t in c['forms']['TOOL']['terms']) or 'nothing'}")

    print("\nG. The sweep cap (SCALE and SCALEF)")
    for r, d in data:
        for c in d["cells"]:
            cap = [f for f in ("SCALE", "SCALEF") if any(t.get("capped") for t in c["forms"][f]["terms"])]
            if cap or c["capped_refits"]:
                mv = {f: c["forms"][f]["terms"][0]["moved"] for f in cap}
                print(f"   {d['dataset']} {c['mode']} {c['seed']}: fit at the cap: {', '.join(f'{f} (last move {mv[f]:.1e})' for f in cap) or 'none'}; chooser's refits at the cap: {', '.join(c['capped_refits']) or 'none'}; "
                      f"CV took {c['forms']['CV']['picked']}, CVALL took {c['forms']['CVALL']['picked']}")

    print("\nH. Datasets at the two ends (advantage of the tool, spread cells)")
    o = sorted(range(D), key=lambda i: A["BESTC"][i])
    print("   ahead of the best classical form in hindsight: " + (", ".join(f"{names[i]} {A['BESTC'][i]:+.2f}" for i in o if A["BESTC"][i] > 1e-6) or "none"))
    o = sorted(range(D), key=lambda i: A["SMOOTH"][i])
    print("   furthest behind SMOOTH: " + ", ".join(f"{names[i]} {A['SMOOTH'][i]:+.2f}" for i in o[:5]))
    print("   furthest ahead of SMOOTH: " + ", ".join(f"{names[i]} {A['SMOOTH'][i]:+.2f}" for i in o[::-1][:5]))
    print(f"   SMOOTH is the best single classical form of the seven in {sum(min(CLASSIC, key=lambda R: A[R][i]) == 'SMOOTH' for i in range(D))} of {D} datasets; "
          + ", ".join(f"{R} in {sum(min(CLASSIC, key=lambda Q: A[Q][i]) == R for i in range(D))}" for R in CLASSIC if R != "SMOOTH"))

    print("\nI. Calibration of the registered probabilities")
    E = an["expectations"]; sc = [e for e in E if e["holds"] is not None]; br = mean([(e["p"] - e["holds"]) ** 2 for e in sc])
    print(f"   {len(sc)} scored; {sum(e['holds'] for e in sc)} hold; probabilities sum to {sum(e['p'] for e in sc):.2f}; Brier score {br:.3f} (always saying 0.5 scores 0.250)")
    for lab, lo, hi in (("p at least 0.60", 0.60, 1.01), ("p from 0.40 to 0.59", 0.40, 0.60), ("p under 0.40", 0.0, 0.40)):
        g = [e for e in sc if lo <= e["p"] < hi]
        print(f"   {lab}: {sum(e['holds'] for e in g)} of {len(g)} hold ({', '.join(e['id'] + ('+' if e['holds'] else '-') for e in g)})")

    print("\nJ. Families (spread cells where TOOL adopted a family): log(TOOLC's error / TOOL's error)")
    fam = [(d, c) for d, c in allsp if any("curves" in t["name"] for t in c["forms"]["TOOL"]["terms"])]
    v = [math.log(c["forms"]["TOOLC"]["rmse"] / c["forms"]["TOOL"]["rmse"]) for d, c in fam]
    print(f"   {len(fam)} cells in {len(set(d['dataset'] for d, c in fam))} datasets; mean {mean(v):+.3f}, median {float(np.median(v)):+.3f}; TOOL better in {sum(x > 1e-6 for x in v)}, worse in {sum(x < -1e-6 for x in v)}, equal in {sum(abs(x) <= 1e-6 for x in v)}")
    for (d, c), x in zip(fam, v):
        print(f"      {d['dataset']} spread {c['seed']}: {x:+.3f}   TOOL {' ; '.join(t['name'] for t in c['forms']['TOOL']['terms'])}   TOOLC {' ; '.join(t['name'] for t in c['forms']['TOOLC']['terms']) or 'nothing'}")

    print("\nK. By fleet size and by length of series (advantage of the tool, spread cells; mean over datasets)")
    for lab, test in (("under 30 subjects", lambda d: d["subjects_kept"] < 30), ("30 to 99", lambda d: 30 <= d["subjects_kept"] < 100), ("100 or more", lambda d: d["subjects_kept"] >= 100),
                      ("16 or fewer observations per subject", lambda d: d["obs_median"] <= 16), ("more than 16", lambda d: d["obs_median"] > 16)):
        idx = [i for i, (r, d) in enumerate(data) if test(d)]
        print(f"   {lab:<38}{len(idx):>3} datasets   " + "  ".join(f"{R} {mean([A[R][i] for i in idx]):+.3f}" for R in ("ALONE", "SMOOTH", "CV", "BESTC", "OLD")) + f"   TOOL adopted in {sum(nad[i] for i in idx)} of {3 * len(idx)} cells")

    print("\nL. Shared cells: the same by what the tool did")
    sh = [(d, c) for r, d in data for c in d["cells"] if c["mode"] == "shared"]
    for lab, test in (("TOOL adopted nothing", lambda c: not c["forms"]["TOOL"]["terms"]), ("TOOL adopted a term", lambda c: bool(c["forms"]["TOOL"]["terms"]))):
        cs = [c for d, c in sh if test(c)]
        print(f"   {lab}: {len(cs)} cells; mean of log(rival's error / TOOL's): " + ", ".join(f"{R} {mean([math.log(err(c, R) / err(c, 'TOOL')) for c in cs]):+.3f}" for R in ("ALONE", "SMOOTH", "CV", "BESTC")))

    print("\nM. Settings the harness chose, and time")
    cells = [c for r, d in data for c in d["cells"]]
    print(f"   input on a log scale: {sum(d['cells'][0]['log_x'] for r, d in data)} of {D} datasets; N = 4 in {sum(d['N'] == 4 for r, d in data)}, N = 5 in {sum(d['N'] == 5 for r, d in data)}")
    print("   noise floor chosen: " + ", ".join(f"{s} in {sum(c['noise_floor'] == s for c in cells)}" for s in (0.03, 0.1, 0.3)) + f" of {len(cells)} cells")
    print(f"   cell time: total {sum(c['sec'] for c in cells):.0f} s, median {float(np.median([c['sec'] for c in cells])):.1f} s, longest {max(c['sec'] for c in cells):.1f} s")

    print("\nN. Synthetic world, each arm (hit rate outside and inside the window; terms adopted)")
    for f in sorted(os.listdir(os.path.join(res, "syn"))):
        if f.endswith(".json"):
            s = json.load(open(os.path.join(res, "syn", f)))
            print(f"   {s['stream']} {s['mode']}, {s['n']} systems, noise {s['noise']}")
            for arm in ("BASE", "OLD", "TOOL", "NULL"):
                a = s["arms"][arm]
                print(f"      {arm:<5} outside {a['outside']:.3f}  inside {a['inside']:.3f}  {a['sec']:>5.0f} s   " + (" ; ".join(t["name"] if isinstance(t, dict) else str(t) for t in a["terms"]) or "none"))

    print("\nO. Synthetic world by the kind of law a system follows: hit rate outside the window, OLD and TOOL (kinds 0 to 2 are the library's own classes)")
    for f in sorted(os.listdir(os.path.join(res, "syn"))):
        if f.endswith(".json"):
            s = json.load(open(os.path.join(res, "syn", f))); kind = np.array(s["kind"]); old = np.array(s["arms"]["OLD"]["per_system_outside"]); new = np.array(s["arms"]["TOOL"]["per_system_outside"])
            print(f"   {s['stream']} {s['mode']}")
            for kj in sorted(set(kind.tolist())):
                m = kind == kj; nm = s["kinds"][kj - 3] if kj >= 3 else f"library class {kj}"
                print(f"      {nm:<18}{int(m.sum()):>4} systems   OLD {old[m].mean():.3f}   TOOL {new[m].mean():.3f}   TOOL - OLD {new[m].mean() - old[m].mean():+.3f}")
            for arm in ("OLD", "TOOL"):
                for t in s["arms"][arm]["terms"]:
                    print(f"      {arm:<5}{t['name']:<22} evidence {t['evidence']:>7}  share {t['share']:.3f}  agreement with each law: " + ", ".join(f"{k} {v:+.2f}" for k, v in t["agreement"].items()))


def table(res):
    """Section P: the registered per-dataset table in a narrow form, for the results text."""
    pool = json.load(open(os.path.join(res, "pool.json")))
    print("\nP. Per dataset, spread cells: advantage of the tool against six rivals, and the number of the three spread cells in which it adopted a term")
    print("| # | list | dataset | subjects | obs | ALONE | OLD | SCALE | SMOOTH | CV | BESTC | adopted |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in pool["candidates"]:
        if r["status"] == "in":
            d = json.load(open(os.path.join(res, "real", r["result"]))); cs = [c for c in d["cells"] if c["mode"] == "spread"]
            print(f"| {r['order']} | {r['chooser']} | {d['dataset']} | {d['subjects_kept']} | {d['obs_median']:.0f} | " + " | ".join(f"{adv(cs, R):+.2f}" for R in ("ALONE", "OLD", "SCALE", "SMOOTH", "CV", "BESTC"))
                  + f" | {sum(bool(c['forms']['TOOL']['terms']) for c in cs)} of {len(cs)} |")


if __name__ == "__main__":
    main(sys.argv[1]); table(sys.argv[1])

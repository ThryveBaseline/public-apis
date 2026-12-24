"""ARC-18: readings of the registered run's saved outputs, made after the outcome. Nothing is fitted here and nothing here
decides anything: the verdicts are those of analysis18.txt. Every summary uses the registered analysis's own functions.

  python3 -s -B read18.py <results folder of the registered run>

R1 was promised before the run (choosers/README.md): part B without the two datasets their chooser flagged. The rest
are descriptions I chose after seeing the outcome."""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "..", "arc17"))
import analyse18 as A  # noqa: E402

res = sys.argv[1]


def load(part):
    rows = [r for r in json.load(open(os.path.join(res, part, "pool.json")))["candidates"] if r["status"] == "in"]
    return [(r, json.load(open(os.path.join(res, part, "real", r["result"])))) for r in rows]


def comp(data, rival, of="T18", mode="spread", what="rmse", classic=A.CLASSIC_B):
    vals = [A.adv([c for c in d["cells"] if c["mode"] == mode], rival, of, what, classic) for _, d in data]
    lost = sum(1 for (_, d), v in zip(data, vals) if v is None and any(A.val(c, of, what, classic) is None for c in d["cells"] if c["mode"] == mode))
    return A.summary(vals, lost), vals


def name(r):
    return f"{r['package']}/{r['item']}"


one, multi = load("one"), load("multi")
print("READINGS of the registered run (after the outcome; they decide nothing)")

print("\nR1 (promised before the run). Part B without the two datasets their chooser flagged as near in subject to panels seen in development")
flag = {"Ecdat/Cigarette", "Ecdat/SumHes"}; rest = [(r, d) for r, d in multi if name(r) not in flag]
for rv in ("GAMM", "CV", "T18s"):
    print(f"   T18 against {rv:<5} all {len(multi)}: {A.fmt(comp(multi, rv)[0])}   without the two ({len(rest)}): {A.fmt(comp(rest, rv)[0])}")
print("   the two themselves, T18 against GAMM and against CV: " + "; ".join(f"{name(r)} {A.adv([c for c in d['cells'] if c['mode'] == 'spread'], 'GAMM', 'T18', 'rmse', A.CLASSIC_B):+.3f} and {A.adv([c for c in d['cells'] if c['mode'] == 'spread'], 'CV', 'T18', 'rmse', A.CLASSIC_B):+.3f}" for r, d in multi if name(r) in flag))

print("\nR2. The datasets named in both parts (the parts are not independent samples)")
both = sorted({name(r) for r, _ in one} & {name(r) for r, _ in multi}); print(f"   {len(both)} in both: " + ", ".join(both))
oa, ob = [(r, d) for r, d in one if name(r) not in both], [(r, d) for r, d in multi if name(r) not in both]
print(f"   part A, T18 against SMOOTH: all {len(one)}: {A.fmt(comp(one, 'SMOOTH', classic=A.CLASSIC_A)[0])}   only in part A ({len(oa)}): {A.fmt(comp(oa, 'SMOOTH', classic=A.CLASSIC_A)[0])}")
print(f"   part B, T18 against GAMM:   all {len(multi)}: {A.fmt(comp(multi, 'GAMM')[0])}   only in part B ({len(ob)}): {A.fmt(comp(ob, 'GAMM')[0])}")

print("\nR3. Part A, shared cells (one cell a dataset): T18 against SMOOTH, dataset by dataset, lowest first")
s, vals = comp(one, "SMOOTH", mode="shared", classic=A.CLASSIC_A); order = sorted(zip(vals, [name(r) for r, _ in one], [d for _, d in one]), key=lambda t: t[0])
for v, n, d in order[:6]:
    c = [c for c in d["cells"] if c["mode"] == "shared"][0]; f = c["forms"]
    print(f"   {n:<36}{v:>+8.3f}   errors: SMOOTH {f['SMOOTH']['rmse']:.3f}  T18 {f['T18']['rmse']:.3f}  T18line {f['T18line']['rmse']:.3f}  T18curve {f['T18curve']['rmse']:.3f}; T18 took {f['T18']['info'].get('kind')}")
v = np.array(sorted(vals)); print(f"   all {len(v)}: mean {v.mean():+.3f}, median {np.median(v):+.3f}; below -0.10 in {int((v < -0.10).sum())}, within 0.10 either way in {int((np.abs(v) <= 0.10).sum())}, above +0.10 in {int((v > 0.10).sum())}")
for k in (1, 2, 3):
    print(f"   without the {k} lowest: mean {v[k:].mean():+.3f}")
took = [[c["forms"]["T18"]["info"].get("kind") for c in d["cells"] if c["mode"] == "shared"][0] for _, d in one]; cur = np.array([t != "line" for t in took]); va = np.array(vals)
print(f"   T18 took a curve in {int(cur.sum())} of {len(took)} shared cells; mean against SMOOTH where it took a curve {va[cur].mean():+.3f}, where it kept the line {va[~cur].mean():+.3f}")
sl = comp(one, "T18line", mode="shared", classic=A.CLASSIC_A)[1]; print(f"   in those {int(cur.sum())} cells, T18 against its own straight line: mean {np.mean([x for x, t in zip(sl, cur) if t]):+.3f}, ahead in {sum(x > 1e-6 for x, t in zip(sl, cur) if t)}, behind in {sum(x < -1e-6 for x, t in zip(sl, cur) if t)}")

print("\nR4. Part B, the dataset where T18 failed in one spread cell (no value, counted behind, as registered)")
for r, d in multi:
    sp = [c for c in d["cells"] if c["mode"] == "spread"]
    if any(c["forms"]["T18"].get("rmse") is None for c in sp):
        good = [c for c in sp if c["forms"]["T18"].get("rmse") is not None]
        print(f"   {name(r)}: T18 ran in {len(good)} of {len(sp)} spread cells; on those, against GAMM {A.adv(good, 'GAMM', 'T18', 'rmse', A.CLASSIC_B):+.3f}, against CV {A.adv(good, 'CV', 'T18', 'rmse', A.CLASSIC_B):+.3f}")
        for rv in ("GAMM", "CV"):
            vals = [A.adv([c for c in d2["cells"] if c["mode"] == "spread" and c["forms"]["T18"].get("rmse") is not None], rv, "T18", "rmse", A.CLASSIC_B) for _, d2 in multi]
            print(f"   T18 against {rv} with that dataset given the value of its {len(good)} cells (not the registered rule): {A.fmt(A.summary(vals, 0))}")

print("\nR5. Calibration over both parts")
an = json.load(open(os.path.join(res, "analysis18.json"))); E = {**an["expectations_A"], **an["expectations_B"]}; got = [k for k in E if E[k]["holds"] is not None]
print(f"   {len(got)} expectations scored: held {sum(E[k]['holds'] for k in got)}, expected from the probabilities {sum(E[k]['p'] for k in got):.2f}, Brier score {np.mean([(E[k]['p'] - E[k]['holds']) ** 2 for k in got]):.3f}")
for lo, hi in ((0.0, 0.2), (0.2, 0.5), (0.5, 0.7), (0.7, 0.8), (0.8, 1.01)):
    ks = [k for k in got if lo <= E[k]["p"] < hi]
    print(f"   given {lo:.2f} to under {min(hi, 1.0):.2f}: {len(ks)} expectations, {sum(E[k]['holds'] for k in ks)} held ({', '.join(ks)})")
print("   the furthest from their outcome: " + ", ".join(f"{k} (p {E[k]['p']:.2f}, {'held' if E[k]['holds'] else 'failed'})" for k in sorted(got, key=lambda k: -abs(E[k]["p"] - E[k]["holds"]))[:6]))

print("\nR6. Part B, spread cells where T18 left the straight line: against its own straight line (T18l) in the same cell")
rows = [(name(r), c["seed"], c["forms"]["T18"]["info"]["kind"], math.log(max(c["forms"]["T18l"]["rmse"], A.RES) / max(c["forms"]["T18"]["rmse"], A.RES))) for r, d in multi for c in d["cells"] if c["mode"] == "spread" and c["forms"]["T18"].get("rmse") is not None and c["forms"]["T18"]["info"]["kind"] != "line"]
grp = lambda k: "additive" if k == "additive" else "single input" if k.startswith("f(x") else "combined argument"  # noqa: E731
for g in ("additive", "single input", "combined argument"):
    v = [x[3] for x in rows if grp(x[2]) == g]
    print(f"   {g:<18}{len(v):>3} cells" + (f": mean {np.mean(v):+.3f}, ahead of the line in {sum(x > 1e-6 for x in v)}, behind in {sum(x < -1e-6 for x in v)}" if v else ""))
v = [x[3] for x in rows]; print(f"   all {len(v)} cells in {len({x[0] for x in rows})} datasets: mean {np.mean(v):+.3f}, ahead in {sum(x > 1e-6 for x in v)}, behind in {sum(x < -1e-6 for x in v)}; the five lowest: " + ", ".join(f"{n} seed {s} {k} {x:+.2f}" for n, s, k, x in sorted(rows, key=lambda t: t[3])[:5]) + "; the five highest: " + ", ".join(f"{n} seed {s} {k} {x:+.2f}" for n, s, k, x in sorted(rows, key=lambda t: -t[3])[:5]))

print("\nR7. What the classical chooser took, and which classical form had the lowest error, spread cells")
for label, data, classic in (("A", one, A.CLASSIC_A), ("B", multi, A.CLASSIC_B)):
    cells = [c for _, d in data for c in d["cells"] if c["mode"] == "spread"]; pick = {}; best = {}
    for c in cells:
        p = c["forms"]["CV"].get("picked"); pick[p] = pick.get(p, 0) + 1; e = {f: c["forms"][f]["rmse"] for f in classic if c["forms"].get(f, {}).get("rmse") is not None}; b = min(e, key=e.get); best[b] = best.get(b, 0) + 1
    print(f"   part {label}, {len(cells)} cells: the chooser took {dict(sorted(pick.items(), key=lambda t: -t[1]))}; lowest error was {dict(sorted(best.items(), key=lambda t: -t[1]))}; the chooser took the form with the lowest error in {sum(c['forms']['CV'].get('picked') == min((f for f in classic if c['forms'].get(f, {}).get('rmse') is not None), key=lambda f: c['forms'][f]['rmse']) for c in cells)} cells")

print("\nR8. Seconds of fitting, summed over every cell (shared and spread), as each harness recorded them")
for label, data in (("A", one), ("B", multi)):
    t = {}
    for _, d in data:
        for c in d["cells"]:
            for f, r in c["forms"].items():
                if f != "CV" and "sec" in r:
                    t[f] = t.get(f, 0.0) + r["sec"]
    print(f"   part {label}: " + ", ".join(f"{f} {v:.0f}" for f, v in sorted(t.items(), key=lambda kv: -kv[1])))
print("   (part A's harness records seconds for the four forms of the rebuilt learner only; in part B a form that shares its fits with another, T18f with T18 and T18fn with T18n, records about 0, and the classical chooser's refits without the ends are in no figure)")

print("\nR9. Part B by the number of inputs")
for k in (2, 3):
    sel = [(r, d) for r, d in multi if d["inputs"] == k]
    print(f"   {k} inputs, {len(sel)} datasets: T18 against GAMM {A.fmt(comp(sel, 'GAMM')[0])}; against CV {A.fmt(comp(sel, 'CV')[0])}; against T18s {A.fmt(comp(sel, 'T18s')[0])}")

print("\nR10. Part A, spread cells: by what T18 took")
for label, test in (("a curve in every spread cell", lambda ks: all(k != "line" for k in ks)), ("the line in every spread cell", lambda ks: all(k == "line" for k in ks)), ("both", lambda ks: len({k == "line" for k in ks}) == 2)):
    sel = [(r, d) for r, d in one if test([c["forms"]["T18"]["info"].get("kind") for c in d["cells"] if c["mode"] == "spread"])]
    print(f"   {label}: {len(sel)} datasets" + (f"; T18 against SMOOTH {A.fmt(comp(sel, 'SMOOTH', classic=A.CLASSIC_A)[0])}; against its own straight line {A.fmt(comp(sel, 'T18line', classic=A.CLASSIC_A)[0])}" if sel else ""))

print("\nR11. Part B, T18 against GAMM dataset by dataset (spread cells): how many are near ties")
s, vals = comp(multi, "GAMM"); v = np.array([x for x in vals if x is not None])
for w in (0.01, 0.02, 0.05):
    print(f"   within {w:.2f} either way: {int((np.abs(v) <= w).sum())} of {len(v)} datasets with a value; ahead by more: {int((v > w).sum())}; behind by more: {int((v < -w).sum())}")
print(f"   median {np.median(v):+.4f}; the three lowest: " + ", ".join(f"{name(r)} {x:+.3f}" for x, r in sorted(((x, r) for x, (r, _) in zip(vals, multi) if x is not None), key=lambda t: t[0])[:3]) + "; the three highest: " + ", ".join(f"{name(r)} {x:+.3f}" for x, r in sorted(((x, r) for x, (r, _) in zip(vals, multi) if x is not None), key=lambda t: -t[0])[:3]))
allline = [(r, d) for r, d in multi if all(c["forms"]["T18"].get("rmse") is not None and c["forms"]["T18"]["info"]["kind"] == "line" for c in d["cells"] if c["mode"] == "spread")]; other = [(r, d) for r, d in multi if (r, d) not in allline and all(c["forms"]["T18"].get("rmse") is not None for c in d["cells"] if c["mode"] == "spread")]
print(f"   datasets where T18 kept the line in every spread cell ({len(allline)}): against GAMM {A.fmt(comp(allline, 'GAMM')[0])}; where it left the line in at least one ({len(other)}): {A.fmt(comp(other, 'GAMM')[0])}")

print("\nR12. Part B, the learner's base against the classical forms with the same kind of mean (spread cells)")
for of, rv, text in (("T18l", "RC", "the learner's straight line against the classical line with a level and slopes per subject"), ("T18a", "ADD", "the learner's additive kind against the classical additive smooth"), ("T18l", "GAMM", "the learner's straight line against GAMM"), ("GAMM", "RC", "GAMM against RC"), ("GAMM", "ADD", "GAMM against ADD"), ("CV", "GAMM", "the classical chooser against GAMM")):
    print(f"   {text}: {A.fmt(comp(multi, rv, of=of)[0])}")

print("\nR13. Part B, the control cells that left the straight line (by the evidence, and with the level left free)")
for r, d in multi:
    for c in d["cells"]:
        for f, key, ev in (("T18n", "kind_by_evidence", "evidence"), ("T18fn", "kind_by_level_free", "evidence_level_free")):
            i = c["forms"].get(f, {}).get("info") or {}
            if c["forms"].get(f, {}).get("rmse") is not None and i.get(key) != "line":
                print(f"   {name(r)} {c['mode']} {c['seed']} ({d['subjects_kept']} subjects) {f}: took {i.get(key)}, its evidence over the line {i.get(ev, {}).get(i.get(key))}, margin {i.get('margin')}, candidates {i.get('candidates')}, kinds whose fit failed {len(i.get('failed', []))}")

print("\nR14. Part B, the evidence over the line of the kinds T18 took where it left the line (all cells, shared and spread)")
ev = sorted(((c["forms"]["T18"]["info"]["evidence"].get(c["forms"]["T18"]["info"]["kind_by_evidence"]), name(r), c["mode"], c["seed"], c["forms"]["T18"]["info"]["kind_by_evidence"], c["forms"]["T18"]["info"]["margin"]) for r, d in multi for c in d["cells"] if c["forms"]["T18"].get("rmse") is not None and c["forms"]["T18"]["info"]["kind_by_evidence"] != "line"), key=lambda t: t[0])
print(f"   {len(ev)} cells; evidence from {ev[0][0]} to {ev[-1][0]}, median {float(np.median([e[0] for e in ev])):.2f}; above 100 in {sum(e[0] > 100 for e in ev)}; margins from {min(e[5] for e in ev)} to {max(e[5] for e in ev)}")
print("   the five highest: " + "; ".join(f"{n} {m} {s} {k} {x}" for x, n, m, s, k, _ in ev[-5:]))
print(f"   cells where the kind taken by the evidence is not the kind that made the predictions (its fit to the whole fleet failed): {sum(c['forms']['T18']['info']['kind_by_evidence'] != c['forms']['T18']['info']['kind'] for _, d in multi for c in d['cells'] if c['forms']['T18'].get('rmse') is not None)}")

print("\nR15. Part A, the three lowest shared cells of R3: each subject's own error (root mean squared, over its held-out points)")
for v, n, d in order[:3]:
    c = [c for c in d["cells"] if c["mode"] == "shared"][0]
    for f in ("SMOOTH", "T18line", "T18"):
        ps = [x for x in c["forms"][f]["per_subject"] if x is not None] if "per_subject" in c["forms"][f] else None
        print(f"   {n:<36}{f:<8}" + ("no record by subject" if ps is None else f"{len(ps)} subjects: lowest {min(ps):.2f}, median {float(np.median(ps)):.2f}, highest {max(ps):.2f}"))
    i = c["forms"]["T18"]["info"]; print(f"   {'':<36}T18 took {i.get('kind')} on an evidence of {i.get('evidence', {}).get(i.get('kind'))} over the line, margin {i.get('margin')}")

print("\nR16. Part B, spread cells, T18 against GAMM: datasets outside a band of 0.02 either way")
gv = [(v, n) for v, n in zip([A.adv([c for c in d["cells"] if c["mode"] == "spread"], "GAMM", "T18", "rmse", A.CLASSIC_B) for r, d in multi], [name(r) for r, d in multi]) if v is not None]
print(f"   {len(gv)} datasets with a value: within 0.02 in {sum(abs(v) <= 0.02 for v, _ in gv)}; above +0.02 in {sum(v > 0.02 for v, _ in gv)}; below -0.02 in {sum(v < -0.02 for v, _ in gv)}")
print(f"   T18 against its own straight line (T18l) on the same measure, datasets where it differs by more than one part in a million: " + ", ".join(f"{n} {v:+.3f}" for v, n in sorted((A.adv([c for c in d["cells"] if c["mode"] == "spread"], "T18l", "T18", "rmse", A.CLASSIC_B), name(r)) for r, d in multi if A.adv([c for c in d["cells"] if c["mode"] == "spread"], "T18l", "T18", "rmse", A.CLASSIC_B) is not None) if abs(v) > A.TIE))

print("\nR17. Part A: every form's error beyond a shared window and inside a covered range (RMSE in units of the standard deviation of the outcomes in the fleet's windows; no fit)")
print("   form       shared cells: median over datasets, and against SMOOTH       spread cells: median over datasets, and against SMOOTH")
for f in ["SMOOTH", "MEAN", "MEANF", "ALONE", "LINE", "SCALE", "SCALEF", "CV", "TOOL", "T18line", "T18curve", "T18"]:
    row = f"   {f:<10}"
    for mode in ("shared", "spread"):
        e = [float(np.exp(np.mean([math.log(max(c["forms"][f]["rmse"], A.RES)) for c in d["cells"] if c["mode"] == mode]))) for r, d in one]
        v = [A.adv([c for c in d["cells"] if c["mode"] == mode], "SMOOTH", f, "rmse", A.CLASSIC_A) for r, d in one]
        row += f" {float(np.median(e)):.2f}   " + ("" if f == "SMOOTH" else A.fmt(A.summary(v, sum(x is None for x in v)))).ljust(44)
    print(row)
sh = [(float(np.exp(np.mean([math.log(max(c["forms"]["SMOOTH"]["rmse"], A.RES)) for c in d["cells"] if c["mode"] == "shared"]))), float(np.exp(np.mean([math.log(max(c["forms"]["SMOOTH"]["rmse"], A.RES)) for c in d["cells"] if c["mode"] == "spread"])))) for r, d in one]
print(f"   SMOOTH's error is at or above 1 (the standard deviation of the windows' outcomes) in {sum(a >= 1 for a, _ in sh)} of {len(sh)} datasets beyond a shared window and in {sum(b >= 1 for _, b in sh)} inside a covered range; under 0.5 in {sum(a < 0.5 for a, _ in sh)} and in {sum(b < 0.5 for _, b in sh)}")
bestsh = [min(max(c["forms"][f]["rmse"], A.RES) for f in A.CLASSIC_A + ["T18", "T18line", "T18curve", "TOOL"] if c["forms"].get(f, {}).get("rmse") is not None) for r, d in one for c in d["cells"] if c["mode"] == "shared"]
print(f"   the lowest error of any form in each shared cell, in hindsight: median {float(np.median(bestsh)):.2f}; under 0.5 in {sum(b < 0.5 for b in bestsh)} of {len(bestsh)} cells; at or above 1 in {sum(b >= 1 for b in bestsh)}")

# R18 onward were added after a fresh instance audited the draft of the results against these outputs: each figure below
# is one the audit computed and the results now cite, made again here so that it comes from committed code.


def sign_p(a, b):
    """exact two-sided sign test on a ahead and b behind (ties left out); not a registered test"""
    n = a + b; k = min(a, b)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2.0 ** n)


def leave(vals, names, drop):
    v = [x for x, n in zip(vals, names) if x is not None and n not in drop]
    return A.fmt(A.summary(v, 0))


print("\nR18. Part B, T18 against GAMM over the datasets with a value: count, median, bands, and the figure without single datasets")
s, vals = comp(multi, "GAMM"); names = [name(r) for r, _ in multi]; v = np.array([x for x in vals if x is not None]); ah, be = int((v > A.TIE).sum()), int((v < -A.TIE).sum())
print(f"   {len(v)} datasets with a value: ahead {ah}, behind {be}; median {np.median(v):+.4f}; exact two-sided sign test p = {sign_p(ah, be):.3f} (not a registered test)")
for w in (0.005, 0.01, 0.02):
    print(f"   by more than {w}: ahead {int((v > w).sum())}, behind {int((v < -w).sum())}, within {int((np.abs(v) <= w).sum())}")
hi = max((x, n) for x, n in zip(vals, names) if x is not None); lo = min((x, n) for x, n in zip(vals, names) if x is not None)
print(f"   highest {hi[1]} {hi[0]:+.3f}; lowest {lo[1]} {lo[0]:+.3f}")
print(f"   without the highest: {leave(vals, names, {hi[1]})}; without the lowest: {leave(vals, names, {lo[1]})}; without both: {leave(vals, names, {hi[1], lo[1]})}")
dh = [d for r, d in multi if name(r) == hi[1]][0]; sp = [c for c in dh["cells"] if c["mode"] == "spread"]
print(f"   on {hi[1]}: the learner's straight line (T18l) against GAMM {A.adv(sp, 'GAMM', 'T18l', 'rmse', A.CLASSIC_B):+.3f}; T18 against T18l {A.adv(sp, 'T18l', 'T18', 'rmse', A.CLASSIC_B):+.3f}")
with_value = [(r, d) for (r, d), x in zip(multi, vals) if x is not None]
print(f"   on the same {len(with_value)} datasets, T18l against GAMM: {A.fmt(comp(with_value, 'GAMM', of='T18l')[0])}")

print("\nR19. Part B, T18 against the classical chooser (CV) over the datasets with a value")
s, vals = comp(multi, "CV"); v = np.array([x for x in vals if x is not None]); ah, be = int((v > A.TIE).sum()), int((v < -A.TIE).sum()); top = sorted(((x, n) for x, n in zip(vals, names) if x is not None), reverse=True)
print(f"   {len(v)} datasets with a value: ahead {ah}, behind {be}; median {np.median(v):+.4f}; exact two-sided sign test p = {sign_p(ah, be):.3f} (not a registered test)")
print("   the four highest: " + ", ".join(f"{n} {x:+.3f}" for x, n in top[:4]))
for k in (1, 2, 3, 4):
    print(f"   without the {k} highest: {leave(vals, names, {n for _, n in top[:k]})}")

print("\nR20. Part A, shared cells: the split of R3 by what T18 took, with medians and with single datasets left out")
s, vs = comp(one, "SMOOTH", mode="shared", classic=A.CLASSIC_A); vl = comp(one, "T18line", mode="shared", classic=A.CLASSIC_A)[1]; n1 = [name(r) for r, _ in one]
tk = [[c["forms"]["T18"]["info"].get("kind") for c in d["cells"] if c["mode"] == "shared"][0] for _, d in one]
cu = sorted((a, b, n) for a, b, n, t in zip(vs, vl, n1, tk) if t != "line"); li = sorted((a, n) for a, n, t in zip(vs, n1, tk) if t == "line")
print(f"   all {len(vs)}: ahead {sum(x > A.TIE for x in vs)}, behind {sum(x < -A.TIE for x in vs)}; exact two-sided sign test p = {sign_p(sum(x > A.TIE for x in vs), sum(x < -A.TIE for x in vs)):.3f} (not a registered test)")
for k in (0, 2, 3):
    c2 = cu[k:]
    print(f"   curve cells{'' if k == 0 else f' without the {k} lowest against SMOOTH'} ({len(c2)}): against SMOOTH mean {np.mean([a for a, _, _ in c2]):+.3f}, median {np.median([a for a, _, _ in c2]):+.3f}; against its own line mean {np.mean([b for _, b, _ in c2]):+.3f}, median {np.median([b for _, b, _ in c2]):+.3f}, ahead of the line in {sum(b > A.TIE for _, b, _ in c2)}, behind in {sum(b < -A.TIE for _, b, _ in c2)}")
print("   curve cells, the curve against the learner's own line: the four highest " + ", ".join(f"{n} {b:+.3f}" for b, n in sorted(((b, n) for _, b, n in cu), reverse=True)[:4]) + "; the four lowest " + ", ".join(f"{n} {b:+.3f}" for b, n in sorted((b, n) for _, b, n in cu)[:4]))
print(f"   line cells ({len(li)}): against SMOOTH mean {np.mean([a for a, _ in li]):+.3f}, median {np.median([a for a, _ in li]):+.3f}, ahead in {sum(a > A.TIE for a, _ in li)}, behind in {sum(a < -A.TIE for a, _ in li)}; the highest is {li[-1][1]} {li[-1][0]:+.3f}; without it mean {np.mean([a for a, _ in li[:-1]]):+.3f}")

print("\nR21. Part B, spread cells: what the learner without combined arguments (T18s) took, and that cell against its own straight line (T18l)")
rows = [(name(r), c["seed"], c["forms"]["T18s"]["info"]["kind"], math.log(max(c["forms"]["T18l"]["rmse"], A.RES) / max(c["forms"]["T18s"]["rmse"], A.RES))) for r, d in multi for c in d["cells"] if c["mode"] == "spread" and c["forms"]["T18s"].get("rmse") is not None]
print(f"   {len(rows)} cells where it ran: the line in {sum(x[2] == 'line' for x in rows)}, another kind in {sum(x[2] != 'line' for x in rows)}")
for g in ("additive", "single input", "combined argument"):
    v = [x[3] for x in rows if x[2] != "line" and grp(x[2]) == g]
    print(f"   {g:<18}{len(v):>3} cells" + (f": mean {np.mean(v):+.3f}, ahead of the line in {sum(x > 1e-6 for x in v)}, behind in {sum(x < -1e-6 for x in v)}" if v else ""))
print(f"   the whole learner (T18) took a curve of a single input in {sum(c['forms']['T18'].get('rmse') is not None and grp(c['forms']['T18']['info']['kind']) == 'single input' and c['forms']['T18']['info']['kind'] != 'line' for _, d in multi for c in d['cells'] if c['mode'] == 'spread')} spread cells")

print("\nR22. Part B, T18 against its own control (T18n: another subject's inputs, shuffled in time), dataset by dataset, spread cells")
s, vals = comp(multi, "T18n"); pairs = sorted((x, n) for x, n in zip(vals, names) if x is not None)
print(f"   {len(pairs)} datasets with a value: the learner ahead of its control on {sum(x > A.TIE for x, _ in pairs)}, behind on {sum(x < -A.TIE for x, _ in pairs)}, level on {sum(abs(x) <= A.TIE for x, _ in pairs)}")
print("   behind: " + ", ".join(f"{n} {x:+.3f}" for x, n in pairs if x < -A.TIE))
for r, d in multi:
    for c in d["cells"]:
        i = c["forms"].get("T18n", {}).get("info") or {}
        if c["forms"].get("T18n", {}).get("rmse") is not None and i.get("kind_by_evidence") != "line":
            print(f"   where the control left the line, {name(r)} {c['mode']} {c['seed']}: error of T18n {c['forms']['T18n']['rmse']:.3f}, of T18 {('%.3f' % c['forms']['T18']['rmse']) if c['forms']['T18'].get('rmse') is not None else 'failed'}")

print("\nR23. Part B: the classical line with pooled levels and slopes (RC) against the learner without drift (T18d0) where that took the line")
dif = [abs(c["forms"]["RC"]["rmse"] - c["forms"]["T18d0"]["rmse"]) for _, d in multi for c in d["cells"] if c["forms"]["T18d0"].get("rmse") is not None and c["forms"]["RC"].get("rmse") is not None and c["forms"]["T18d0"]["info"]["kind"] == "line"]
dsp = [abs(c["forms"]["RC"]["rmse"] - c["forms"]["T18d0"]["rmse"]) for _, d in multi for c in d["cells"] if c["mode"] == "spread" and c["forms"]["T18d0"].get("rmse") is not None and c["forms"]["RC"].get("rmse") is not None and c["forms"]["T18d0"]["info"]["kind"] == "line"]
print(f"   cells where T18d0 took the line: {len(dif)} of all, {len(dsp)} of the spread cells; largest difference between its error and RC's: {max(dif)} and {max(dsp)}")


def nonfinite(x, path=""):
    if isinstance(x, dict):
        return [p for k, y in x.items() for p in nonfinite(y, path + "/" + str(k))]
    if isinstance(x, list):
        return [p for k, y in enumerate(x) for p in nonfinite(y, path + f"[{k}]")]
    return [path] if isinstance(x, float) and not math.isfinite(x) else []


print("\nR24. Values that are not finite numbers in the result files (per-subject lists left out)")
for label, data in (("A", one), ("B", multi)):
    hits = [(name(r), c["mode"], c["seed"], f, p) for r, d in data for c in d["cells"] for f, rec in c["forms"].items() for p in nonfinite({k: y for k, y in rec.items() if k != "per_subject"})]
    print(f"   part {label}: {len(hits)}" + "".join(f"\n      {n} {m} {s} {f}: {p}" for n, m, s, f, p in hits))
for r, d in multi:
    for c in d["cells"]:
        i = c["forms"].get("T18", {}).get("info") or {}
        if i.get("failed"):
            print(f"   {name(r)} {c['mode']} {c['seed']}: T18 lost {len(i['failed'])} of {i.get('candidates')} candidates ({', '.join(str(x) for x in i['failed'])}); took {i.get('kind')}")

print("\nR25. Datasets under different names with the same number of subjects and observations read (a sign that they may be one panel)")
recs = [("A", name(r), d.get("subjects_read", d.get("subjects")), d.get("observations_read", d.get("observations"))) for r, d in one] + [("B", name(r), d["subjects_read"], d["observations_read"]) for r, d in multi]
seen = {}
for p, n, a, b in recs:
    seen.setdefault((a, b), []).append((p, n))
for (a, b), who in sorted(seen.items(), key=lambda t: str(t[0])):
    if len({n for _, n in who}) > 1 and a is not None:
        print(f"   {a} subjects, {b} observations: " + ", ".join(f"{n} (part {p})" for p, n in who))

print("\nR26. Two counts the results cite: the sign test on part A's registered count, and R2 with a pair left out that R25 and same_panel_out.txt show to be one panel under two names")
s, vals = comp(one, "SMOOTH", classic=A.CLASSIC_A); ah, be = sum(x > A.TIE for x in vals), sum(x < -A.TIE for x in vals)
print(f"   part A, spread cells, T18 against SMOOTH: ahead {ah}, behind {be}; exact two-sided sign test p = {sign_p(ah, be):.3f} (not a registered test)")
pair = {"Ecdat/Males", "wooldridge/wagepan"}; oa2 = [(r, d) for r, d in oa if name(r) not in pair]; ob2 = [(r, d) for r, d in ob if name(r) not in pair]
print(f"   only in part A, without that pair ({len(oa2)}): T18 against SMOOTH {A.fmt(comp(oa2, 'SMOOTH', classic=A.CLASSIC_A)[0])}")
print(f"   only in part B, without that pair ({len(ob2)}): T18 against GAMM {A.fmt(comp(ob2, 'GAMM')[0])}")

# ---- readings added after the second pass of the audit of the results text (see RESULTS.md, section 14). The second
# pass found that several corrections taken from the first pass had cut a mean at one end only, or had given a count
# from one measure beside a mean from another. Each figure it gave is made again here from the saved result files.

FAIL2 = {"agridat/diggle.cow", "usdatasets/voter_count_spec_tbl_df"}


def counts(vals):
    v = [x for x in vals if x is not None]; a, b = sum(x > A.TIE for x in v), sum(x < -A.TIE for x in v)
    return f"ahead {a}, behind {b}, median {np.median(v):+.3f}, sign test p = {sign_p(a, b):.2f}"


print("\nR27. Part A, shared cells: T18 against ALONE, CV and SMOOTH, with the count and the median on each measure, and without the two datasets of the main failure (R15)")
for rv in ("ALONE", "CV", "SMOOTH"):
    for w in ("rmse", "median"):
        s, vals = comp(one, rv, mode="shared", what=w, classic=A.CLASSIC_A)
        print(f"   {rv:<7}{'registered measure' if w == 'rmse' else 'median absolute error':<22}{A.fmt(s)}; {counts(vals)}; without the two: {leave(vals, n1, FAIL2)}")

print("\nR28. Part B, T18 against the classical chooser (CV): the low end beside the high end of R19")
s, vals = comp(multi, "CV"); low = sorted((x, n) for x, n in zip(vals, names) if x is not None); top = low[::-1]
print("   the four lowest: " + ", ".join(f"{n} {x:+.3f}" for x, n in low[:4]))
for k in (1, 2):
    print(f"   without the {k} lowest: {leave(vals, names, {n for _, n in low[:k]})}; without the {k} highest and the {k} lowest: {leave(vals, names, {n for _, n in low[:k]} | {n for _, n in top[:k]})}")

print("\nR29. Part B, T18 against its own control (T18n), spread cells: how far ahead and behind (R22 gives the names)")
s, vals = comp(multi, "T18n"); v = np.array([x for x in vals if x is not None])
print(f"   {len(v)} datasets with a value: {counts(vals)}")
for w in (0.01, 0.05, 0.1):
    print(f"   by more than {w}: ahead {int((v > w).sum())}, behind {int((v < -w).sum())}, within {int((np.abs(v) <= w).sum())}")

print("\nR30. Part B, T18 against GAMM on the two other measures (R18 has the registered one)")
for w, lab in (("median", "median absolute error"), ("hit", "share within 0.25, T18 minus GAMM")):
    s, vals = comp(multi, "GAMM", what=w)
    print(f"   {lab}: {A.fmt(s)}; {counts(vals)}")

print("\nR31. Part A, shared cells, the cells where T18 took the line: against SMOOTH without the lowest, beside R20's figure without the highest")
print(f"   line cells ({len(li)}): the lowest is {li[0][1]} {li[0][0]:+.3f}; without it mean {np.mean([a for a, _ in li[1:]]):+.3f}; without the highest and the lowest {np.mean([a for a, _ in li[1:-1]]):+.3f}")

print("\nNotes on earlier readings, added after the second pass of the audit of the results text")
print("   R17: the column headed 'median over datasets' is the median over datasets of each dataset's geometric mean error over its cells. 'Inside a covered range' there means the spread cells; that their held-out points lie inside the range the fleet's windows cover is not recorded in the result files.")
print("   R24 and the unguarded step (CORRECTIONS.md, entry 3): the result files record each kind's evidence as a difference from the line's sum over the folds (fleet18.py, where 'rel' is made). A value that is not a number in any fold of the line's weighing would leave the line's own recorded entry not a number, and R24 finds that in one cell only.")

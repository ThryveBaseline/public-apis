"""ARC-16 post-hoc 1: the menu class with the library taken out. python3 -s -B menu_out.py <analysis16.json> <classes.json> <out.json>

Not registered. Written after the registered outcome was read. Expectations are in EXPECT.md, committed before this ran.

The frozen class table asks two questions of every law. "Can one learned curve hold it?" is asked with the library taken
out of the law and of the curve. "Does the menu hold it?" is asked with the library left in both: the squared correlation
of the formula and the law on the box. The tool itself always has the library, so a law that is a library term plus a menu
formula is held by the menu arm and is still called "not in the menu" by the table.

This script computes the menu score both ways from the formulas (no response and no prediction is read for that), checks
that the first way reproduces the frozen table, and then recomputes the three blind expectations that use the menu class
(E12b, E12c and, for the lab's laws, the cells of E6 and E7) with the second way's classes. The registered verdicts are
those of score16.py with the frozen table. Nothing here replaces them."""
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "arc15"))
import build15 as B  # noqa: E402
import build16 as G  # noqa: E402
import classes16 as C  # noqa: E402
import score16 as SC  # noqa: E402
import tool15 as T  # noqa: E402

RAW = C.unit


def unit_out(v):
    """as classes16.unit, with the constant and the library taken out first (the projection the curve score uses)"""
    v = np.asarray(v, float); v = v - T._Q @ (T._Q.T @ v); n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 * np.sqrt(len(v)) else np.zeros_like(v)


def main(apath, cpath, outp):
    frozen = json.load(open(cpath)); seeds = frozen["seeds"]; blind = os.path.join(HERE, "..", "blind")
    fams, _, _ = G.state(blind, seeds); fine = [T.fine_all(f) if len(f["grid"]) > 1 else [(None, f["members"][0][0], f["members"][0][1])] for f in fams]
    rows = {}; bad = 0
    print("stream, kind | library left in (the frozen table's way): score, formula | library taken out: score, formula | class by each")
    for sname, kname, fn, dial, text in G.quantities(blind, seeds):
        ds = B.blind_dials(dial); H = np.stack([B.blind_raw(fn, a)(T.REF) for a in ds]); ranged = isinstance(dial, (tuple, list)); fr = frozen["table"][sname][kname]
        C.unit = RAW; (ts, tn), (fs, fname) = C.menu_scores(H, fams, fine); raw = max(ts, fs if ranged else 0.0)
        C.unit = unit_out; (to, tno), (fo, fnameo) = C.menu_scores(H, fams, fine); out = max(to, fo if ranged else 0.0); C.unit = RAW
        same = abs(round(ts, 4) - fr["menu_term"]) < 1e-9 and tn == fr["menu_formula"]; bad += not same
        c_raw = fr["class_menu"]; c_out = "language" if c_raw == "language" else "menu" if out >= C.MENU else "no"
        rows[(sname, kname)] = {"raw": round(raw, 4), "raw_formula": tn if ts >= (fs if ranged else 0) else fname, "out": round(out, 4), "out_formula": tno if to >= (fo if ranged else 0) else fnameo, "class_raw": c_raw, "class_out": c_out}
        r = rows[(sname, kname)]
        print(f"  {sname:<10}{kname:<32}| {r['raw']:.3f} {r['raw_formula']:<32} | {r['out']:.3f} {r['out_formula']:<32} | {c_raw:<5} {c_out:<5}{'  CHANGES' if c_raw != c_out else ''}{'' if same else '  DIFFERS FROM THE FROZEN TABLE'}", flush=True)
    print(f"\nthe first way reproduces the frozen table's menu score and formula for {len(rows) - bad} of {len(rows)} quantities")
    ch = [(k, r) for k, r in rows.items() if r["class_raw"] != r["class_out"]]
    print(f"classes that change: {len(ch)} of {len(rows)}: " + "; ".join(f"{k[0]} {k[1]} {r['class_raw']} -> {r['class_out']} ({r['raw']:.3f} -> {r['out']:.3f}, {r['out_formula']})" for k, r in ch))
    print(f"blind quantities in the menu: {sum(r['class_raw'] == 'menu' for k, r in rows.items() if k[0].startswith('BLIND'))} by the frozen table, {sum(r['class_out'] == 'menu' for k, r in rows.items() if k[0].startswith('BLIND'))} with the library taken out")

    A = json.load(open(apath)); cohort = {s["name"]: s.get("cohort") for s in A["meta"]["streams"]}
    def cells(which, blind_):
        cs = SC.cells(A, blind=True) if blind_ else SC.cells(A, SC.LAB)
        for c in cs:
            key = (c["stream"] if c["stream"] in frozen["table"] else "COVER", c["kind"]); c["menu"] = rows[key][which]
        return cs
    f = lambda a, b: (lambda c: SC.d(c, a, b))  # noqa: E731
    print("\nthe expectations that use the menu class, with each way's classes (cells; mean over systems)")
    for which, label in (("class_raw", "library left in (registered)"), ("class_out", "library taken out          ")):
        bl = cells(which, True); lab = cells(which, False)
        for grp, pick in (("every cohort", lambda c: True), ("lab cohort alone", lambda c: cohort.get(c["stream"]) == "lab"), ("outside cohort alone", lambda c: cohort.get(c["stream"]) == "outside")):
            b = [c for c in bl if pick(c) and c["menu"] == "no" and c["curve"] == "curve" and c["covered"]]; m = [c for c in bl if pick(c) and c["menu"] == "menu"]
            print(f"  {label} {grp:<21} E12b NAME - SYM, not in the menu, class curve, covered: {len(b):>2} cells {SC.wmean(b, f('NAME', 'SYM')):+.3f} | E12c SYM - NAME, in the menu: {len(m):>2} cells {SC.wmean(m, f('SYM', 'NAME')):+.3f}")
        a = [c for c in lab if c["curve"] == "curve" and c["menu"] == "no" and c["covered"]]; nm = [c for c in lab if c["curve"] == "curve" and c["mode"] == "shared" and c["uncovered"] and c["menu"] == "menu"]
        print(f"  {label} the lab's laws        E7b LEARN - SYM, not in the menu, covered: {len(a):>2} cells {SC.wmean(a, f('LEARN', 'SYM')):+.3f} | E7c SYM - LEARN, in the menu, not covered, shared: {len(nm):>2} cells {SC.wmean(nm, f('SYM', 'LEARN')):+.3f} | E6b NAME - LEARN, the same cells {SC.wmean(nm, f('NAME', 'LEARN')):+.3f}")
    print("\nblind cells whose class changes: SYM, LEARN, NAME outside")
    for c in SC.cells(A, blind=True):
        r = rows[(c["stream"], c["kind"])]
        if r["class_raw"] != r["class_out"]:
            print(f"  {c['stream']:<8}{c['mode']:<7}{c['kind']:<30} {r['class_raw']} -> {r['class_out']}  curve class {c['curve']}, coverage {c['cov']:.2f}  SYM {c['g']['SYM']['out']:.3f} LEARN {c['g']['LEARN']['out']:.3f} NAME {c['g']['NAME']['out']:.3f}  NAME - SYM {f('NAME', 'SYM')(c):+.3f}")
    json.dump({f"{k[0]} {k[1]}": r for k, r in rows.items()}, open(outp, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])

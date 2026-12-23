"""ARC-16 class table. python3 -s classes16.py <n> <blind folder or -> <seed LAWS> <seed LAB> <seed BLIND> <classes.json>

Computed from the formulas and from where the streams' points lie. No response of any system and no prediction is read.
For every kind that adds a term (the lab's and the blind authors'):

  menu      can tool15's menu of formulas hold the term? For every family the dial is tuned to the term (golden section from
            the best member of the finer grid); the score is the squared correlation of formula and term on the box. For a
            quantity with a parameter per system: one formula for every value of the parameter (`term`), or one family with
            a dial for each value (`family`), each at its worst over seven values. Class `menu` at 0.99 or more.
  curve     can tool16 hold it as one learned curve? For every hypothesis (an argument and a multiplier) the best curve on
            the tool's own knots is fitted to the term with the library taken out of both; the score is the share of the
            term's remainder that curve holds, on the box. With a parameter per system: the curve fitted at the middle
            value, at its worst over the seven. Class `curve` at 0.98 or more, `near` at 0.90, otherwise `beyond`.
  language  the best single library feature (class `language` at 0.99: the term adds nothing).
  coverage  for each window mode, read off the stream itself: the share of the kind's outside test points at which the
            argument of the best hypothesis lies inside the range that the fleet's training points cover (0.5% to 99.5%
            of them). A learned curve says something outside a system's window only where this is so."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "arc15"))
import build15 as B  # noqa: E402
import build16 as G  # noqa: E402
import tool15 as T  # noqa: E402
import tool16 as L  # noqa: E402

MENU, CURVE, NEAR, LANGUAGE, K = 0.99, 0.98, 0.90, 0.99, 24


def unit(v):
    v = v - v.mean()
    return v / np.linalg.norm(v)


def menu_scores(H, fams, fine):
    """H: the term at each parameter value, on the box (rows). Returns the best single formula and the best family, with their scores"""
    U = np.stack([unit(h) for h in H]); mid = len(H) // 2; best_t = (0.0, "-"); best_f = (0.0, "-")
    def corr2(fn, u):
        with np.errstate(all="ignore"):
            v = fn(T.REF)
        return float((unit(v) @ u) ** 2) if np.all(np.isfinite(v)) and v.std() > 1e-9 else -1.0
    for fam, mem in zip(fams, fine):
        V = np.stack([unit(g(T.REF)) for _, _, g in mem]); C = (U @ V.T) ** 2
        if C.max() < 0.8:
            continue
        tuned = []
        for a in range(len(H)):
            b = int(C[a].argmax()); val, fn = float(C[a, b]), mem[b][2]; name = mem[b][1]
            if len(mem) >= 2:
                ts = [t for t, _, _ in mem]; fwd = (lambda t: math.log(t)) if fam["log"] else (lambda t: t); inv = (lambda v: math.exp(v)) if fam["log"] else (lambda v: v)
                v, e = L.gmax(lambda v: corr2(fam["make"](inv(v)), U[a]), fwd(ts[max(b - 1, 0)]), fwd(ts[min(b + 1, len(ts) - 1)]), 16)
                if e > val:
                    val, fn, name = e, fam["make"](inv(v)), fam["fmt"].replace("{t}", f"{inv(v):.4g}")
            tuned.append((val, fn, name))
        one = min(corr2(tuned[mid][1], U[a]) for a in range(len(H)))
        if one > best_t[0]:
            best_t = (one, tuned[mid][2])
        fam_score = min(t[0] for t in tuned)
        if fam_score > best_f[0]:
            best_f = (fam_score, fam["name"])
    return best_t, best_f


def curve_scores(H, bases):
    """the best hypothesis: a curve fitted at the middle parameter value, scored at every value (library out of term and curve alike)"""
    Q = T._Q; out = lambda v: v - Q @ (Q.T @ v); Ho = np.stack([out(h - h.mean()) for h in H]); mid = len(H) // 2; best = (-1.0, None)  # noqa: E731
    for h, (bs, Bo, pinv) in bases.items():
        fit = Bo @ (pinv @ Ho[mid]); nf = fit @ fit
        score = min(float((fit @ ho) ** 2 / (nf * (ho @ ho))) for ho in Ho) if nf > 1e-12 else 0.0
        if score > best[0]:
            best = (score, h)
    return best


def main(n, blind, seeds, outp):
    fams, _, ss = G.state(blind, seeds); fine = [T.fine_all(f) if len(f["grid"]) > 1 else [(None, f["members"][0][0], f["members"][0][1])] for f in fams]
    Q = T._Q; bases = {}
    for h in L.HYPS:
        bs = L.basis(h, K); Bo = bs["Bref"] - Q @ (Q.T @ bs["Bref"]); bases[h] = (bs, Bo, np.linalg.pinv(Bo))
    lib = np.stack([unit(f(T.REF)) for _, f in T.LIB]); table = {}; made = {}
    for sname, kname, fn, dial, text in G.quantities(blind, seeds):
        ds = B.blind_dials(dial); H = np.stack([B.blind_raw(fn, a)(T.REF) for a in ds]); ranged = isinstance(dial, (tuple, list))
        (ts, tn), (fs, fname) = menu_scores(H, fams, fine); cs, ch = curve_scores(H, bases); bs = bases[ch][0]; lang = float(((np.stack([unit(h) for h in H]) @ lib.T) ** 2).min(0).max())
        menu_best = max(ts, fs if ranged else 0.0)
        row = {"formula": text, "parameter": "none" if dial is None else "per system" if ranged else "constant", "language": round(lang, 4), "menu_term": round(ts, 4), "menu_formula": tn, "menu_family": round(fs, 4) if ranged else None,
               "menu_family_name": fname if ranged else None, "curve": round(cs, 4), "hypothesis": bs["name"], "argument": L.ARGS[ch[0]][0], "multiplier": L.MULT[ch[1]][0],
               "class_menu": "language" if lang >= LANGUAGE else "menu" if menu_best >= MENU else "no", "class_curve": "curve" if cs >= CURVE else "near" if cs >= NEAR else "beyond", "coverage": {}}
        for stream in ss:  # the kind's own streams (the lab's COVER kinds are also in COVERlo and COVERhi)
            if kname not in [k["name"] for k in stream[1]] or not (stream[0] == sname or (sname == "COVER" and stream[0].startswith("COVER"))):
                continue
            for mode in G.MODES:
                if (stream[0], mode) not in made:
                    made[(stream[0], mode)] = G.make(stream, mode, n)
                st = made[(stream[0], mode)]; ki = st["names"].index(kname); u = bs["af"](st["Xtr"]).ravel(); lo, hi = np.quantile(u, [0.005, 0.995]); uo = bs["af"](st["Xout"][st["kind"] == ki])
                row["coverage"][f"{stream[0]}_{mode}"] = round(float(((uo >= lo) & (uo <= hi)).mean()), 3)
        table.setdefault(sname, {})[kname] = row
        cov = row["coverage"]; c2 = [cov.get(f"{sname}_{m}") for m in G.MODES]
        print(f"{sname:<10}{kname:<30} menu {row['class_menu']:<8} {menu_best:.3f} {tn if ts >= (fs if ranged else 0) else fname:<34} curve {row['class_curve']:<6} {cs:.3f} {bs['name']:<16} coverage shared {c2[0]} spread {c2[1]}", flush=True)
    json.dump({"thresholds": {"menu": MENU, "curve": CURVE, "near": NEAR, "language": LANGUAGE}, "seeds": seeds, "n": n, "table": table}, open(outp, "w"), indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]), None if sys.argv[2] == "-" else sys.argv[2], [int(a) for a in sys.argv[3:6]], sys.argv[6])

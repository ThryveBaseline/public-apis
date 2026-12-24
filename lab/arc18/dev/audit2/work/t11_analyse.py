"""analyse18.py on fabricated result files, against a reading of its docstring written apart: the floor of 0.001 on every error, failures of
T18 (dataset lost: out of the mean, behind in the count), of a rival (cell left out), of the harness, of the control; the main figure, the
strongest single form, B14, B15 ('clearly ahead'), the control count over shared and spread cells, the per-part report of the fits; PROB."""
import sys, os, io, json, shutil, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
import analyse18 as AN
assert os.path.dirname(os.path.abspath(AN.__file__)) == ARC
print("PROB: A entries", sum(k[0] == "A" for k in AN.PROB), "B entries", sum(k[0] == "B" for k in AN.PROB), "| sums", round(sum(v for k, v in AN.PROB.items() if k[0] == "A"), 2), round(sum(v for k, v in AN.PROB.items() if k[0] == "B"), 2), "| keys", sorted(AN.PROB, key=lambda k: (k[0], int(k[1:]))) == [f"A{i}" for i in range(1, 11)] + [f"B{i}" for i in range(1, 16)])
FA = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH", "CV", "TOOL", "TOOLC", "T18", "T18line", "T18curve", "T18d0"]; FB = ["OWN", "WITHIN", "RC", "ADD", "GAMM", "CV", "OLD", "T18l", "T18a", "T18s", "T18", "T18d0", "T18n"]; CA = FA[:7]; CB = FB[:5]


def fabricate(O, seed):
    g = np.random.default_rng(seed); shutil.rmtree(O, ignore_errors=True)
    for part, forms, nd in (("one", FA, 10), ("multi", FB, 12)):
        os.makedirs(os.path.join(O, part, "real")); rows = []
        for i in range(nd):
            base = float(np.exp(g.normal(-1, 0.5))); cells = []
            for mode, s in [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]:
                fm = {}
                for f in forms:
                    r = base * float(np.exp(g.normal(0.15 if not f.startswith("T18") else 0.0, 0.25))); info = {}
                    if f.startswith("T18"):
                        info = {"kind": str(g.choice(["line", "line", "f(x1)", "additive", "f(z1+z2)"])), "capped": bool(g.random() < 0.1), "failed": (["additive"] if g.random() < 0.1 else []), "line_moved_in_folds": int(g.integers(0, 3))}
                    if f in ("GAMM", "RC"):
                        info = {"capped": bool(g.random() < 0.15)}
                    if f == "T18n":
                        info["kind"] = "line" if g.random() < 0.9 else "additive"
                    fm[f] = {"rmse": r, "median": 0.6 * r * float(np.exp(g.normal(0, 0.1))), "hit": float(g.uniform(0.2, 0.9)), "info": info}
                cells.append({"mode": mode, "seed": s, "forms": fm})
            fail = lambda c, f: c["forms"].__setitem__(f, {"error": "x", "rmse": None, "info": {}})  # noqa: E731
            if i == 0:
                fail(cells[2], "T18")
            if i == 1:
                fail(cells[1], "GAMM" if part == "multi" else "SMOOTH")
            if i == 2:
                for c in cells:
                    for f in forms:
                        c["forms"][f]["rmse"] = float(10 ** g.uniform(-9, -3.5)); c["forms"][f]["median"] = c["forms"][f]["rmse"] / 2
            if i == 3 and part == "multi":
                fail(cells[0], "T18n"); cells[3]["forms"]["T18n"]["info"]["kind"] = "f(x1)"
            if i == 4:
                for c in cells[1:]:
                    fail(c, "CV")
            if i == 5:
                cells = cells[1:]
            if i == 6:
                fail(cells[0], "T18")
            if i == 7:
                fail(cells[1], "T18d0"); fail(cells[2], "T18s" if part == "multi" else "T18line")
            name = f"{i:03d}_pk__D{i}.json"; json.dump({"dataset": f"pk/D{i}", "subjects_kept": int(g.integers(8, 60)), "N": 8, "cells": cells}, open(os.path.join(O, part, "real", name), "w")); rows.append({"order": str(i + 1), "chooser": "r", "package": "pk", "item": f"D{i}", "status": "in", "result": name})
        rows += [{"order": str(nd + 1), "chooser": "r", "package": "pk", "item": "H", "status": "harness failed", "detail": "x"}, {"order": str(nd + 2), "chooser": "r", "package": "pk", "item": "N", "status": "not eligible", "detail": "x"}, {"order": str(nd + 3), "chooser": "r", "package": "pk", "item": "X", "status": "dropped", "detail": "x"}]
        json.dump({"commit": "x", "part": part, "candidates": rows}, open(os.path.join(O, part, "pool.json"), "w"))


def own_reading(O, part, classic):
    pool = json.load(open(os.path.join(O, part, "pool.json")))["candidates"]; data = [json.load(open(os.path.join(O, part, "real", r["result"]))) for r in pool if r["status"] == "in"]; nh = sum(r["status"] == "harness failed" for r in pool)

    def get(c, f, what):
        if f == "BESTC":
            v = [c["forms"][k][what] for k in classic if c["forms"][k]["rmse"] is not None]
            return None if not v else max(v) if what == "hit" else min(v)
        x = c["forms"].get(f)
        return None if x is None or x["rmse"] is None else x[what]

    def comp(rival, of="T18", mode="spread", what="rmse"):
        vals = []; lost = nh
        for d in data:
            cs = [c for c in d["cells"] if c["mode"] == mode]
            if any(get(c, of, what) is None for c in cs):
                lost += 1; continue
            v = [(get(c, of, what) - get(c, rival, what)) if what == "hit" else math.log(max(get(c, rival, what), 1e-3) / max(get(c, of, what), 1e-3)) for c in cs if get(c, rival, what) is not None]
            if v:
                vals.append(sum(v) / len(v))
        v = np.array(vals); n = len(v)
        if n == 0:
            return dict(n=0, mean=None, lo=None, hi=None, ahead=0, behind=lost)
        b = v[np.random.default_rng(18).integers(0, n, (2000, n))].mean(1)
        return dict(n=n, mean=float(v.mean()), lo=float(np.quantile(b, 0.025)), hi=float(np.quantile(b, 0.975)), ahead=int((v > 1e-6).sum()), behind=int((v < -1e-6).sum()) + lost)
    return data, comp


def check(O):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        AN.main(O)
    txt = buf.getvalue(); out = json.load(open(os.path.join(O, "analysis18.json"))); bad = []

    def same(a, b, what):
        for k in ("n", "mean", "lo", "hi", "ahead", "behind"):
            if (a[k] is None) != (b[k] is None) or (a[k] is not None and abs(a[k] - b[k]) > 1e-9):
                bad.append((what, k, a[k], b[k]))
    data, comp = own_reading(O, "one", CA); sm, tl, mn, cv, d0, ln, sh, hit = comp("SMOOTH"), comp("TOOL"), comp("MEAN"), comp("CV"), comp("T18d0"), comp("T18line"), comp("SMOOTH", mode="shared"), comp("SMOOTH", what="hit")
    for k, v in (("vs_SMOOTH", sm), ("vs_TOOL", tl), ("vs_MEAN", mn), ("vs_CV", cv), ("vs_T18d0", d0), ("vs_T18line", ln), ("shared_vs_SMOOTH", sh), ("hit_minus_SMOOTH", hit)):
        same(out["A"][k], v, "A " + k)
    EA = {"A1": sm["mean"] >= -0.10, "A2": abs(sm["mean"]) <= 0.10, "A3": tl["mean"] >= 0.15, "A4": mn["mean"] > 0, "A5": cv["mean"] > 0, "A6": hit["mean"] > 0, "A7": d0["mean"] > 0, "A8": ln["mean"] >= 0.10, "A9": sh["mean"] >= -0.10, "A10": sm["ahead"] > sm["behind"]}
    data, comp = own_reading(O, "multi", CB); single = {f: comp(f) for f in CB}; strongest = min((f for f in CB if single[f]["mean"] is not None), key=lambda f: single[f]["mean"]); gm, cv, ts, od, wi, hit, sl, d0 = comp("GAMM"), comp("CV"), comp("T18s"), comp("OLD"), comp("WITHIN", mode="shared"), comp("CV", what="hit"), comp("T18l", of="T18s"), comp("T18d0")
    main_fig = min(cv["mean"], single[strongest]["mean"]); clear = cv["lo"] > 0 and single[strongest]["lo"] > 0; ctrl = [c["forms"]["T18n"]["info"].get("kind") for d in data for c in d["cells"] if c["forms"]["T18n"]["rmse"] is not None]; kept = sum(k == "line" for k in ctrl)
    took = [c["forms"]["T18"]["info"].get("kind") for d in data for c in d["cells"] if c["mode"] == "spread" and c["forms"]["T18"]["rmse"] is not None]; other = sum(k != "line" for k in took)
    for k, v in (("vs_GAMM", gm), ("vs_CV", cv), ("vs_T18s", ts), ("vs_OLD", od), ("shared_vs_WITHIN", wi), ("hit_minus_CV", hit), ("T18s_vs_T18l", sl), ("vs_T18d0", d0)):
        same(out["B"][k], v, "B " + k)
    for k, v in (("strongest_single", strongest), ("main_figure", main_fig), ("clearly_ahead", bool(clear)), ("control_kept", [kept, len(ctrl)])):
        if out["B"][k] != v and not (isinstance(v, float) and abs(out["B"][k] - v) < 1e-9):
            bad.append(("B " + k, out["B"][k], v))
    EB = {"B1": gm["mean"] > 0, "B2": gm["mean"] >= 0.10, "B3": cv["mean"] > 0, "B4": main_fig > 0, "B5": ts["mean"] >= 0.03, "B6": ts["mean"] <= -0.03, "B7": sl["mean"] > 0, "B8": kept >= 0.95 * len(ctrl), "B9": od["mean"] > 0, "B10": other >= 0.5 * len(took), "B11": hit["mean"] > 0, "B12": wi["mean"] > 0, "B13": strongest in ("ADD", "GAMM"), "B14": d0["mean"] > 0, "B15": bool(clear)}
    for lab, E in (("A", EA), ("B", EB)):
        for k, v in E.items():
            if out[f"expectations_{lab}"][k]["holds"] != bool(v):
                bad.append((k, out[f"expectations_{lab}"][k]["holds"], bool(v)))
    fits = {}
    for d in data:
        for c in d["cells"]:
            for f, r in c["forms"].items():
                if f.startswith("T18") or f in ("GAMM", "RC"):
                    t = fits.setdefault(f, [0, 0, 0, 0]); t[1] += 1
                    if r["rmse"] is not None:
                        t[0] += 1; t[2] += bool(r["info"].get("capped")); t[3] += r["info"].get("line_moved_in_folds", 0)
    for f, t in fits.items():
        if f"{f} ran in {t[0]} of {t[1]} cells, {t[2]} at the cap" not in txt:
            bad.append(("fits report", f, t))
        if f.startswith("T18") and f"{f} {t[3]}" not in txt.split("moved to another optimum: ")[2]:
            bad.append(("line moved", f, t))
    if f"the control kept the line in {kept} of {len(ctrl)} cells, shared and spread" not in txt or ("clearly ahead (the 95% intervals against CV and against " + strongest + " both above 0): " + ("yes" if clear else "no")) not in txt:
        bad.append(("printed control or clearly-ahead line",))
    return bad, dict(vs_GAMM=round(gm["mean"], 4), lost_T18=gm["behind"] - int(0), n=gm["n"], main=round(main_fig, 4), strongest=strongest, clear=bool(clear), control=f"{kept}/{len(ctrl)}", B14=round(d0["mean"], 4), holds_A=sum(EA.values()), holds_B=sum(EB.values())), txt


O = os.path.join(HERE, "mock"); total = 0
for seed in (1, 2, 3, 4):
    fabricate(O, seed); bad, s, txt = check(O); total += len(bad); print(f"fabricated set {seed}: disagreements {len(bad)} {bad[:3]} | {s}")
print("disagreements in all:", total)
# the floor alone: one dataset of eight where T18 is at 2e-4 and GAMM at 5e-4 (both under the floor), and one where T18 is at 1e-9 and GAMM at 0.5
fabricate(O, 9); p = os.path.join(O, "multi", "real", "008_pk__D8.json"); d = json.load(open(p))
for c in d["cells"]:
    c["forms"]["T18"]["rmse"] = 2e-4; c["forms"]["GAMM"]["rmse"] = 5e-4
json.dump(d, open(p, "w")); p = os.path.join(O, "multi", "real", "009_pk__D9.json"); d = json.load(open(p))
for c in d["cells"]:
    c["forms"]["T18"]["rmse"] = 1e-9; c["forms"]["GAMM"]["rmse"] = 0.5
json.dump(d, open(p, "w")); data, comp = own_reading(O, "multi", CB); buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    AN.main(O)
line = {l.split()[0]: l for l in buf.getvalue().splitlines() if l.startswith("pk/D8") or l.startswith("pk/D9")}
print("floor: advantage against GAMM printed for the dataset with both under the floor:", line["pk/D8"].split()[7], "| for T18 at 1e-9 against GAMM at 0.5:", line["pk/D9"].split()[7], f"(log(0.5/0.001) = {math.log(500):.2f}; without a floor {math.log(0.5 / 1e-9):.1f})")
shutil.rmtree(O, ignore_errors=True)

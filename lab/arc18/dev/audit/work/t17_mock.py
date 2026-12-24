"""analyse18.py on fabricated result files, against an independent reading of PREREG 4.5, 5 and 6"""
import json, math, os, sys, shutil, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "mock"); shutil.rmtree(O, ignore_errors=True); g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
FA = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH", "OLD", "TOOLC", "TOOL", "NULLT", "CV", "CVALL", "T18", "T18line", "T18curve", "T18d0"]
FB = ["OWN", "WITHIN", "RC", "ADD", "GAMM", "T18l", "T18a", "T18s", "T18", "T18n", "OLD", "CV"]
def form(fail=False, kind=None):
    if fail:
        return {"error": "x", "rmse": None, "info": {}}
    return {"rmse": float(np.exp(g.normal(-0.5, 0.4))), "median": float(np.exp(g.normal(-1, 0.4))), "hit": float(g.uniform(0.2, 0.9)), "info": {"kind": kind} if kind else {}}
def make(part, forms, nd):
    os.makedirs(os.path.join(O, part, "real")); rows = []; truth = []
    for i in range(nd):
        name = f"d{i}"; cells = []; modes = [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]
        if i == 3:
            modes = modes[1:]  # no shared cell
        if i == 4:
            modes = modes[:3]  # one spread cell lost
        for mode, seed in modes:
            fs = {}
            for f in forms:
                fail = (i == 1 and f == "T18" and mode == "spread" and seed == 2) or (i == 2 and f in ("SMOOTH", "GAMM", "CV") and mode == "spread" and seed == 1) or (i == 5 and f in ("T18s", "T18d0") and seed == 3) or (i == 6 and f == "T18n" and seed == 1 and mode == "spread") or (i == 7 and f == "T18" and mode == "shared")
                kind = (g.choice(["line", "f(x1)", "additive", "f(z1+z2)"], p=[0.5, 0.2, 0.2, 0.1]) if f in ("T18", "T18s") else g.choice(["line", "f(x2)"], p=[0.93, 0.07]) if f == "T18n" else None)
                fs[f] = form(fail, None if kind is None else str(kind))
            cells.append({"mode": mode, "seed": seed, "forms": fs})
        json.dump({"dataset": name, "subjects_kept": 10, "N": 8, "cells": cells}, open(os.path.join(O, part, "real", name + ".json"), "w")); rows.append({"order": str(i + 1), "chooser": "r1", "package": "p", "item": name, "status": "in", "result": name + ".json"}); truth.append(cells)
    rows.append({"order": str(nd + 1), "chooser": "r2", "package": "p", "item": "hf", "status": "harness failed", "detail": "x"}); rows.append({"order": str(nd + 2), "chooser": "r2", "package": "p", "item": "ne", "status": "not eligible", "detail": "x"}); rows.append({"order": str(nd + 3), "chooser": "r2", "package": "p", "item": "dr", "status": "dropped", "detail": "x"})
    json.dump({"candidates": rows}, open(os.path.join(O, part, "pool.json"), "w")); return truth
TA = make("one", FA, 10); TB = make("multi", FB, 9)
r = subprocess.run([sys.executable, "-s", "-B", os.path.join(HERE, "..", "arc18", "analyse18.py"), O], capture_output=True, text=True); open(os.path.join(O, "analysis18.txt"), "w").write(r.stdout + r.stderr); res = json.load(open(os.path.join(O, "analysis18.json")))
# independent reading
def adv(truth, of, rival, mode="spread", what="rmse", harness_failed=1):
    vals = []; lost = harness_failed
    for cells in truth:
        cs = [c for c in cells if c["mode"] == mode]
        if not cs:
            continue  # nothing to compare
        if any(c["forms"][of]["rmse"] is None for c in cs):
            lost += 1; continue  # the form failed in a cell of the mode: no value, counted behind
        v = [(c["forms"][of]["hit"] - c["forms"][rival]["hit"]) if what == "hit" else math.log(c["forms"][rival][what] / c["forms"][of][what]) for c in cs if c["forms"][rival]["rmse"] is not None]
        if v:
            vals.append(float(np.mean(v)))
    vals = np.array(vals); return float(vals.mean()), int((vals > 1e-6).sum()), int((vals < -1e-6).sum()) + lost
chk = []
def same(lab, mine, theirs):
    ok = all(abs(a - b) < 1e-9 for a, b in zip(mine, (theirs["mean"], theirs["ahead"], theirs["behind"]))); chk.append(ok); print(("ok  " if ok else "DIFF"), lab, [round(x, 4) for x in mine], round(theirs["mean"], 4), theirs["ahead"], theirs["behind"])
A = res["A"]; same("A vs SMOOTH", adv(TA, "T18", "SMOOTH"), A["vs_SMOOTH"]); same("A vs TOOL", adv(TA, "T18", "TOOL"), A["vs_TOOL"]); same("A vs MEAN", adv(TA, "T18", "MEAN"), A["vs_MEAN"]); same("A vs CV", adv(TA, "T18", "CV"), A["vs_CV"]); same("A vs T18d0", adv(TA, "T18", "T18d0"), A["vs_T18d0"]); same("A vs T18line", adv(TA, "T18", "T18line"), A["vs_T18line"]); same("A shared vs SMOOTH", adv(TA, "T18", "SMOOTH", "shared"), A["shared_vs_SMOOTH"]); same("A hit vs SMOOTH", adv(TA, "T18", "SMOOTH", what="hit"), A["hit_minus_SMOOTH"])
sm = adv(TA, "T18", "SMOOTH"); want = {"A1": sm[0] >= -0.10, "A2": abs(sm[0]) <= 0.10, "A3": adv(TA, "T18", "TOOL")[0] >= 0.15, "A4": adv(TA, "T18", "MEAN")[0] > 0, "A5": adv(TA, "T18", "CV")[0] > 0, "A6": adv(TA, "T18", "SMOOTH", what="hit")[0] > 0, "A7": adv(TA, "T18", "T18d0")[0] > 0, "A8": adv(TA, "T18", "T18line")[0] >= 0.10, "A9": adv(TA, "T18", "SMOOTH", "shared")[0] >= -0.10, "A10": sm[1] > sm[2]}
B = res["B"]; singles = {f: adv(TB, "T18", f) for f in ("OWN", "WITHIN", "RC", "ADD", "GAMM")}; strongest = min(singles, key=lambda f: singles[f][0]); cv = adv(TB, "T18", "CV"); main = min(cv[0], singles[strongest][0])
same("B vs GAMM", singles["GAMM"], B["vs_GAMM"]); same("B vs CV", cv, B["vs_CV"]); same("B vs T18s", adv(TB, "T18", "T18s"), B["vs_T18s"]); same("B vs OLD", adv(TB, "T18", "OLD"), B["vs_OLD"]); same("B shared vs WITHIN", adv(TB, "T18", "WITHIN", "shared"), B["shared_vs_WITHIN"]); same("B hit vs CV", adv(TB, "T18", "CV", what="hit"), B["hit_minus_CV"]); same("B T18s vs T18l", adv(TB, "T18s", "T18l"), B["T18s_vs_T18l"])
print("strongest", strongest, B["strongest_single"], "main", round(main, 4), round(B["main_figure"], 4)); chk.append(strongest == B["strongest_single"] and abs(main - B["main_figure"]) < 1e-9)
ctrl_all = [c["forms"]["T18n"]["info"]["kind"] for cells in TB for c in cells if c["forms"]["T18n"]["rmse"] is not None]; ctrl_spread = [c["forms"]["T18n"]["info"]["kind"] for cells in TB for c in cells if c["mode"] == "spread" and c["forms"]["T18n"]["rmse"] is not None]
took = [c["forms"]["T18"]["info"]["kind"] for cells in TB for c in cells if c["mode"] == "spread" and c["forms"]["T18"]["rmse"] is not None]
print("control kept (all cells)", sum(k == "line" for k in ctrl_all), len(ctrl_all), "| spread cells only", sum(k == "line" for k in ctrl_spread), len(ctrl_spread), "| analysis says", B["control_kept"])
ts = adv(TB, "T18", "T18s"); want.update({"B1": singles["GAMM"][0] > 0, "B2": singles["GAMM"][0] >= 0.10, "B3": cv[0] > 0, "B4": main > 0, "B5": ts[0] >= 0.03, "B6": ts[0] <= -0.03, "B7": adv(TB, "T18s", "T18l")[0] > 0, "B8": sum(k == "line" for k in ctrl_all) >= 0.95 * len(ctrl_all), "B9": adv(TB, "T18", "OLD")[0] > 0, "B10": sum(k != "line" for k in took) >= 0.5 * len(took), "B11": adv(TB, "T18", "CV", what="hit")[0] > 0, "B12": adv(TB, "T18", "WITHIN", "shared")[0] > 0, "B13": strongest in ("ADD", "GAMM")})
got = {**{k: v["holds"] for k, v in res["expectations_A"].items()}, **{k: v["holds"] for k, v in res["expectations_B"].items()}}
bad = [k for k in want if bool(want[k]) != got[k]]; print("verdicts that differ from the independent reading:", bad or "none"); print("all figures agree:", all(chk))

"""ARC-17: the registered figures and the verdict on each expectation, from the result files alone.

  python3 -s -B analyse17.py <results folder>

Real world. For a dataset and a rival, the advantage of the tool is the mean over the dataset's spread cells of
log(rival's error / TOOL's error): positive when the tool is ahead. The dataset is the unit: means over datasets, an
interval from resampling datasets (2,000 draws), and the number of datasets on each side. BESTC is the best of the seven
classical forms in each cell, chosen with the answers in hand. FALLBACK is the tool where it adopted a term and CV's pick
where it adopted nothing; it needs no fit of its own.
The main figure is the lower of two means: the tool's advantage against CV, and its advantage against the strongest single
classical form, which is the one of the seven with the lowest mean advantage for the tool over these datasets. The outside
chooser tests each form one observation beyond a window, so on long series it can pick badly; its own loss, log(CV's error
/ BESTC's error), is reported beside the figures against it.
Failures. A dataset where TOOL failed in a spread cell, or where the harness itself failed, has no value: it is left out of
the means and counted behind in every count. Where a rival failed in a cell, that cell is left out of that dataset's
mean for that rival and the table marks it. Differences under 1e-6 are level: neither ahead nor behind.
Synthetic world. Hit rate outside the window, every system, TOOL minus OLD, with an interval from resampling systems."""
import glob
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

CLASSIC = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"]; RIVALS = CLASSIC + ["CV", "BESTC", "CVALL", "OLD", "TOOLC", "FALLBACK"]; TIE = 1e-6; NSYN = 6; LONG = 16


def err(cell, form):
    if form == "BESTC":
        v = [cell["forms"][f]["rmse"] for f in CLASSIC if cell["forms"][f]["rmse"] is not None]
        return min(v) if v else None
    if form == "FALLBACK":
        return cell["forms"]["TOOL"]["rmse"] if cell["forms"]["TOOL"]["terms"] or cell["forms"]["TOOL"]["rmse"] is None else cell["forms"]["CV"]["rmse"]
    return cell["forms"][form]["rmse"]


def adv(cells, rival, of="TOOL"):
    """the mean over the cells where both ran of log(rival's error / the tool's), and the number of those cells"""
    v = [math.log(max(err(c, rival), 1e-12) / max(err(c, of), 1e-12)) for c in cells if err(c, rival) is not None and err(c, of) is not None]
    return (float(np.mean(v)) if v else None), len(v)


def summary(vals, rng, lost=0):
    """lost: datasets without a value because the tool or the harness failed there; they are counted behind"""
    v = np.array([x for x in vals if x is not None]); n = len(v)
    if n == 0:  # no dataset with a value: nothing to average; the lost ones still stand in the counts
        return {"n": 0, "mean": None, "lo": None, "hi": None, "ahead": 0, "behind": lost, "level": 0, "of": lost} if lost else None
    b = v[rng.integers(0, n, (2000, n))].mean(1)
    return {"n": n, "mean": float(v.mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)), "ahead": int((v > TIE).sum()), "behind": int((v < -TIE).sum()) + lost,
            "level": int((np.abs(v) <= TIE).sum()), "of": n + lost}


def rank(v):
    """ranks from 1, ties sharing their mean rank"""
    v = np.asarray(v, float); o = np.argsort(v, kind="stable"); r = np.empty(len(v)); r[o] = np.arange(1, len(v) + 1)
    for x in np.unique(v):
        r[v == x] = r[v == x].mean()
    return r


# the probability given to each expectation before the run (PREREG.md, section 6)
PROB = {"E1": 0.60, "E2": 0.75, "E3": 0.70, "E4": 0.27, "E4b": 0.63, "E4c": 0.72, "E5": 0.55, "E6": 0.15, "E7": 0.85, "E8": 0.12, "E9": 0.70, "E9b": 0.60, "E10": 0.40, "E11": 0.50, "E11b": 0.55, "E12": 0.50,
        "E13": 0.45, "E14": 0.65, "E15": 0.80, "E16": 0.85, "E17": 0.20, "E17b": 0.40, "E18": 0.55}


def main(res):
    pool = json.load(open(os.path.join(res, "pool.json"))); rows = pool["candidates"]; out = {"pool": {s: sum(r["status"] == s for r in rows) for s in ("in", "not eligible", "dropped", "harness failed")}}; nh = out["pool"]["harness failed"]
    print(f"REAL WORLD. {len(rows)} candidates: " + ", ".join(f"{v} {k}" for k, v in out["pool"].items()))
    for r in rows:
        if r["status"] != "in":
            print(f"   {r['order']:>3} {r['chooser']:<10} {r['package']}/{r['item']}: {r['status']} ({r.get('detail', '')})")
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in rows if r["status"] == "in"]; D = len(data); rng = np.random.default_rng(17)
    A = {m: {R: [] for R in RIVALS} for m in ("spread", "shared")}; failed = {"spread": [], "shared": []}; cells = {"spread": [], "shared": []}; FB = []; CVA = []; CVB = []; part = 0
    print(f"\n{'advantage of the tool, spread cells':<44}{'subj':>5}{'obs':>5}{'N':>3}" + "".join(f"{R[:7]:>8}" for R in RIVALS) + "   TOOL adopted (per spread cell)")
    for r, d in data:
        by = {m: [c for c in d["cells"] if c["mode"] == m] for m in A}; line = ""
        for m in ("spread", "shared"):
            cc = by[m]; cells[m] += cc; bad = any(err(c, "TOOL") is None for c in cc)
            if bad:
                failed[m].append(d["dataset"])
            for R in RIVALS:
                a, k = (None, 0) if bad or not cc else adv(cc, R); A[m][R].append(a)
                if m == "spread":
                    line += "    fail" if bad else ("       -" if a is None else f"{a:>+7.2f}" + ("*" if k < len(cc) else " ")); part += a is not None and k < len(cc)
        has = d["dataset"] not in failed["spread"] and bool(by["spread"])
        FB.append(adv(by["spread"], "CV", "FALLBACK")[0] if has else None); CVA.append(adv(by["spread"], "CV", "CVALL")[0] if has else None); CVB.append(adv(by["spread"], "CV", "BESTC")[0] if has else None)
        took = " | ".join(", ".join(t["name"] for t in c["forms"]["TOOL"]["terms"]) or "nothing" for c in by["spread"])
        print(f"{r['order']:>3} {r['chooser']:<9} {d['dataset'][:30]:<31}{d['subjects_kept']:>5}{d['obs_median']:>5.0f}{d['N']:>3}" + line + "   " + took + ("" if not d.get("cells_failed") else f"   [cells lost: {'; '.join(f'{m} {s}' for m, s, e in d['cells_failed'])}]"))
    if part:
        print("   * the rival failed in a spread cell of this dataset: the mean is over the cells where both ran")
    lost = {m: len(failed[m]) + nh for m in A}; S = {m: {R: summary(A[m][R], rng, lost[m]) for R in RIVALS} for m in A}; fb = summary(FB, rng, lost["spread"])
    out["fallback_against_cv"] = fb; out["datasets"] = D; out["tool_failed"] = failed; out["harness_failed"] = nh; out["spread"] = S["spread"]; out["shared"] = S["shared"]
    for m in ("spread", "shared"):
        print(f"\n{m} cells, over datasets: mean advantage [interval from resampling datasets], datasets with the tool ahead : behind : level" + (f" ({lost[m]} without a value, where the tool or the harness failed, are counted behind)" if lost[m] else ""))
        for R in RIVALS:
            s = S[m][R]
            if s:
                print(f"   TOOL against {R:<8} " + ("no dataset with a value   " if s["mean"] is None else f"{s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}]") + f"   {s['ahead']} : {s['behind']} : {s['level']}   of {s['of']}")
    if fb and fb["mean"] is not None:
        print(f"\nspread cells: FALLBACK against CV (positive when FALLBACK is ahead) {fb['mean']:+.3f} [{fb['lo']:+.3f}, {fb['hi']:+.3f}]   {fb['ahead']} : {fb['behind']} : {fb['level']}   of {fb['of']}")
    cva = summary(CVA, rng); out["cvall_against_cv"] = cva; long = [v for (r, d), v in zip(data, CVB) if v is not None and d["obs_median"] > LONG]; short = [v for (r, d), v in zip(data, CVB) if v is not None and d["obs_median"] <= LONG]
    out["chooser_loss"] = {"all": float(np.mean(long + short)) if long + short else None, "long": [float(np.mean(long)) if long else None, len(long)], "short": [float(np.mean(short)) if short else None, len(short)]}
    if cva:
        print(f"spread cells: CVALL against CV (positive when the chooser does better with the tool on its list) {cva['mean']:+.3f} [{cva['lo']:+.3f}, {cva['hi']:+.3f}]   {cva['ahead']} : {cva['behind']} : {cva['level']}   of {cva['of']}")
    if long + short:
        print(f"spread cells: the classical chooser's own loss, log(CV's error / BESTC's error): {np.mean(long + short):+.3f} over {len(long + short)} datasets; "
              + (f"{np.mean(long):+.3f}" if long else "none") + f" over the {len(long)} with a median of more than {LONG} observations per subject, " + (f"{np.mean(short):+.3f}" if short else "none") + f" over the other {len(short)}")
    allc = cells["spread"] + cells["shared"]; nullc = [c for c in allc if c["forms"]["NULLT"]["rmse"] is not None]; nul = [c for c in nullc if c["forms"]["NULLT"]["terms"]]
    ad = [c for c in cells["spread"] if c["forms"]["TOOL"]["terms"]]; fam = [c for c in cells["spread"] if any("curves" in t["name"] for t in c["forms"]["TOOL"]["terms"])]
    famadv = [math.log(max(err(c, "TOOLC"), 1e-12) / max(err(c, "TOOL"), 1e-12)) for c in fam if err(c, "TOOLC") is not None and err(c, "TOOL") is not None]
    size = {k: [c for c in nullc if lo <= c["subjects"] <= hi] for k, (lo, hi) in {"under 100": (0, 99), "100 to 199": (100, 199), "200 or more": (200, 10 ** 9)}.items()}
    nsize = {k: [sum(bool(c["forms"]["NULLT"]["terms"]) for c in v), len(v)] for k, v in size.items()}; picks = {}
    for c in cells["spread"]:
        for ch in ("CV", "CVALL"):
            k = c["forms"][ch]["picked"] or "none"; picks.setdefault(ch, {}).setdefault(k, 0); picks[ch][k] += 1
    out["cells"] = {"spread": len(cells["spread"]), "shared": len(cells["shared"]), "null_ran": len(nullc), "null_adopted": len(nul), "null_by_subjects": nsize, "tool_adopted_spread": len(ad), "family_spread": len(fam),
                    "family_advantage": float(np.mean(famadv)) if famadv else None, "picks": picks}
    print(f"\ncells: {len(cells['spread'])} spread, {len(cells['shared'])} shared. The shuffled control adopted a term in {len(nul)} of the {len(nullc)} where it ran (by subjects kept: "
          + ", ".join(f"{k} {a} of {b}" for k, (a, b) in nsize.items()) + f"). TOOL adopted a term in {len(ad)} of {len(cells['spread'])} spread cells, a family in {len(fam)}"
          + (f" (there, TOOL against TOOLC {np.mean(famadv):+.3f})" if famadv else "") + f".\noutside choosers took, in spread cells: {picks}")
    cap = {f: sum(any(t.get("capped") for t in c["forms"][f]["terms"]) for c in allc) for f in ("SCALE", "SCALEF")}; capr = sum(bool(c.get("capped_refits")) for c in allc); out["sweep_cap"] = {"fits": cap, "cells_with_capped_refits": capr}
    print("fits that stopped at the sweep cap:", {k: v for k, v in cap.items() if v} or "none", "| cells with a chooser's refit stopped at the cap:", capr)
    forms_failed = {f: sum(c["forms"][f]["rmse"] is None for c in allc) for f in CLASSIC + ["OLD", "TOOLC", "TOOL", "NULLT", "CV", "CVALL"]}; out["forms_failed"] = forms_failed; print("cells in which a form failed:", {k: v for k, v in forms_failed.items() if v} or "none")

    syn = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(res, "syn", "*.json")))]; out["synthetic"] = []
    print("\nSYNTHETIC WORLD. hit rate outside the window, every system")
    for d in syn:
        a = d["arms"]; t, o = np.array(a["TOOL"]["per_system_outside"]), np.array(a["OLD"]["per_system_outside"]); n = len(t); r2 = np.random.default_rng([17, len(out["synthetic"])]); b = (t - o)[r2.integers(0, n, (2000, n))].mean(1)
        row = {"stream": d["stream"], "mode": d["mode"], "BASE": a["BASE"]["outside"], "OLD": a["OLD"]["outside"], "TOOL": a["TOOL"]["outside"], "diff": float((t - o).mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)),
               "null_terms": [x["name"] for x in a["NULL"]["terms"]], "tool_terms": [x["name"] for x in a["TOOL"]["terms"]], "old_terms": [x["name"] for x in a["OLD"]["terms"]]}
        out["synthetic"].append(row)
        print(f"   {d['stream']:<8}{d['mode']:<7} BASE {row['BASE']:.3f}  OLD {row['OLD']:.3f}  TOOL {row['TOOL']:.3f}  TOOL - OLD {row['diff']:+.3f} [{row['lo']:+.3f}, {row['hi']:+.3f}] | OLD: {'; '.join(row['old_terms']) or 'none'} | TOOL: {'; '.join(row['tool_terms']) or 'none'} | shuffled: {'; '.join(row['null_terms']) or 'none'}")

    # the expectations of PREREG.md, in its order; one without the figures it needs is not scored
    E = []; NO = "not scored: no dataset with a value"

    def ex(k, text, p, val, test, show=None, no=NO):
        E.append((k, text, p, None if val is None else bool(test(val)), no if val is None else (show(val) if show else f"{val:+.3f}")))

    def mean(R, mode="spread"):
        return None if S[mode][R] is None else S[mode][R]["mean"]
    sp_n = len(cells["spread"])
    ex("E1", "TOOL against ALONE: mean at least +0.25, and ahead in at least 70% of datasets", PROB["E1"], S["spread"]["ALONE"], lambda s: s["mean"] is not None and s["mean"] >= 0.25 and s["ahead"] >= 0.7 * s["of"], lambda s: ("no dataset with a value" if s["mean"] is None else f"{s['mean']:+.3f}") + f", ahead in {s['ahead']} of {s['of']}")
    ex("E2", "TOOL against LINE: mean at least +0.25", PROB["E2"], mean("LINE"), lambda v: v >= 0.25)
    ex("E3", "TOOL against OLD: mean at least +0.10", PROB["E3"], mean("OLD"), lambda v: v >= 0.10)
    ex("E4", "TOOL against CV: mean within 0.15 of zero", PROB["E4"], mean("CV"), lambda v: abs(v) <= 0.15)
    ex("E4b", "TOOL against CV: mean below -0.15 (the tool behind)", PROB["E4b"], mean("CV"), lambda v: v < -0.15)
    single = [R for R in CLASSIC if mean(R) is not None]; b1 = min(single, key=mean) if single else None; main_fig = None if b1 is None or mean("CV") is None else min(mean("CV"), mean(b1))
    out["main"] = {"strongest_single_classical": b1, "against_it": None if b1 is None else mean(b1), "against_cv": mean("CV"), "figure": main_fig}
    ex("E4c", "the main figure (the lower of the tool's mean advantage against CV and against the strongest single classical form): below -0.15", PROB["E4c"], main_fig, lambda v: v < -0.15,
       lambda v: f"{v:+.3f} (against CV {mean('CV'):+.3f}; strongest single classical form {b1}, {mean(b1):+.3f})")
    ex("E5", "TOOL against SCALE: mean below zero", PROB["E5"], mean("SCALE"), lambda v: v < 0)
    ex("E6", "TOOL against SMOOTH: mean above zero", PROB["E6"], mean("SMOOTH"), lambda v: v > 0)
    ex("E7", "TOOL against BESTC: mean at most -0.15", PROB["E7"], mean("BESTC"), lambda v: v <= -0.15)
    ex("E8", "TOOL against CVALL: mean at least zero", PROB["E8"], mean("CVALL"), lambda v: v >= 0)
    small, large = nsize["under 100"], nsize["200 or more"]
    ex("E9", "fleets under 100 subjects: the shuffled control adopts a term in at most 5% of cells", PROB["E9"], small if small[1] else None, lambda v: v[0] <= 0.05 * v[1], lambda v: f"{v[0]} of {v[1]}", "not scored: no such cell")
    ex("E9b", "fleets of 200 subjects or more (at least 8 cells): the shuffled control adopts a term in at least 10% of cells", PROB["E9b"], large if large[1] >= 8 else None, lambda v: v[0] >= 0.10 * v[1], lambda v: f"{v[0]} of {v[1]}", "not scored: fewer than 8 such cells")
    ex("E10", "TOOL adopts a term in at least 80% of spread cells", PROB["E10"], len(ad) if sp_n else None, lambda v: v >= 0.8 * sp_n, lambda v: f"{v} of {sp_n}", "not scored: no cell")
    ex("E11", "TOOL adopts a family in at least 15% of spread cells", PROB["E11"], len(fam) if sp_n else None, lambda v: v >= 0.15 * sp_n, lambda v: f"{v} of {sp_n}", "not scored: no cell")
    ex("E11b", "where a family is adopted (at least 3 cells), TOOL against TOOLC: mean above zero", PROB["E11b"], float(np.mean(famadv)) if len(famadv) >= 3 else None, lambda v: v > 0, lambda v: f"{v:+.3f} on {len(famadv)} cells", "not scored: fewer than 3 cells")
    ex("E12", "shared cells, TOOL against CV: mean above zero", PROB["E12"], mean("CV", "shared"), lambda v: v > 0)
    ex("E16", "FALLBACK against TOOL: FALLBACK no worse (the tool's mean advantage over it at most zero)", PROB["E16"], mean("FALLBACK"), lambda v: v <= 0)
    ex("E17", "FALLBACK against CV: mean above zero", PROB["E17"], None if not fb else fb["mean"], lambda v: v > 0)
    ex("E17b", "CVALL against CV: an outside chooser does better with the tool on its list (mean of log(CV's error / CVALL's) above zero)", PROB["E17b"], None if not cva else cva["mean"], lambda v: v > 0)
    pairs = [(d["subjects_kept"], a) for (r, d), a in zip(data, A["spread"]["BESTC"]) if a is not None]
    rho = float(np.corrcoef(rank([p[0] for p in pairs]), rank([p[1] for p in pairs]))[0, 1]) if len(pairs) >= 6 and len(set(p[0] for p in pairs)) > 1 and len(set(p[1] for p in pairs)) > 1 else None; out["rank_correlation_subjects_bestc"] = rho
    ex("E18", "more subjects, more advantage (at least 6 datasets): rank correlation of subjects kept with the advantage against BESTC above zero", PROB["E18"], rho, lambda v: v > 0, lambda v: f"{v:+.3f} on {len(pairs)} datasets",
       "not scored: fewer than 6 datasets, or all of one size or one advantage")
    dd = [r["diff"] for r in out["synthetic"]] if len(out["synthetic"]) == NSYN else None; nosyn = f"not scored: {len(out['synthetic'])} of {NSYN} synthetic results"
    ex("E13", "synthetic: TOOL - OLD at least -0.03 in every stream and mode", PROB["E13"], dd, lambda v: min(v) >= -0.03, lambda v: f"lowest {min(v):+.3f}", nosyn)
    ex("E14", "synthetic: mean of TOOL - OLD between -0.02 and +0.03", PROB["E14"], dd, lambda v: -0.02 <= float(np.mean(v)) <= 0.03, lambda v: f"{np.mean(v):+.3f}", nosyn)
    ex("E15", "synthetic: the shuffled control adopts nothing in every stream and mode", PROB["E15"], dd, lambda v: all(not r["null_terms"] for r in out["synthetic"]), lambda v: f"{sum(bool(r['null_terms']) for r in out['synthetic'])} of {NSYN} adopted", nosyn)
    print("\nEXPECTATIONS")
    for k, text, p, ok, got in E:
        print(f"   {k:<5}{'not scored' if ok is None else ('HOLDS' if ok else 'FAILS'):<11}p = {p:.2f}  {text}: {got}")
    sc = [e for e in E if e[3] is not None]; nb = len(failed["spread"])
    print(f"   {sum(bool(e[3]) for e in sc)} of {len(sc)} scored expectations hold; the probabilities given to them sum to {sum(e[2] for e in sc):.2f}" + (f"; the tool failed on {nb} dataset(s): {failed['spread']}" if nb else "") + (f"; the harness failed on {nh}" if nh else ""))
    out["expectations"] = [{"id": k, "text": t, "p": p, "holds": ok, "got": g} for k, t, p, ok, g in E]; json.dump(out, open(os.path.join(res, "analysis17.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])

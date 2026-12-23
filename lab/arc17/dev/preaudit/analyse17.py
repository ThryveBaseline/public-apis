"""ARC-17: the registered figures and the verdict on each expectation, from the result files alone.

  python3 -s -B analyse17.py <results folder>

Real world. For a dataset and a rival, the advantage of the tool is the mean over the dataset's spread cells of
log(rival's error / TOOL's error): positive when the tool is ahead. The dataset is the unit: means over datasets, an
interval from resampling datasets (2,000 draws), and the number of datasets on each side. BESTC is the best of the seven
classical forms in each cell, chosen with the answers in hand. A dataset where TOOL failed in a spread cell is left out of
the means and counted against the tool.
Synthetic world. Hit rate outside the window, every system, TOOL minus OLD, with an interval from resampling systems."""
import glob
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

CLASSIC = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"]; RIVALS = CLASSIC + ["CV", "BESTC", "CVALL", "OLD", "TOOLC"]


def err(cell, form):
    if form == "BESTC":
        v = [cell["forms"][f]["rmse"] for f in CLASSIC if cell["forms"][f]["rmse"] is not None]
        return min(v) if v else None
    return cell["forms"][form]["rmse"]


def adv(cells, rival):
    v = [math.log(err(c, rival) / err(c, "TOOL")) for c in cells if err(c, rival) is not None and err(c, "TOOL") is not None]
    return float(np.mean(v)) if v else None


def summary(vals, rng):
    v = np.array([x for x in vals if x is not None]); n = len(v)
    if n == 0:
        return None
    b = v[rng.integers(0, n, (2000, n))].mean(1)
    return {"n": n, "mean": float(v.mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)), "ahead": int((v > 0).sum()), "behind": int((v < 0).sum())}


def main(res):
    pool = json.load(open(os.path.join(res, "pool.json"))); rows = pool["candidates"]; out = {"pool": {s: sum(r["status"] == s for r in rows) for s in ("in", "not eligible", "dropped", "harness failed")}}
    print(f"REAL WORLD. {len(rows)} candidates: " + ", ".join(f"{v} {k}" for k, v in out["pool"].items()))
    for r in rows:
        if r["status"] != "in":
            print(f"   {r['order']:>3} {r['chooser']:<10} {r['package']}/{r['item']}: {r['status']} ({r.get('detail', '')})")
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in rows if r["status"] == "in"]; D = len(data); rng = np.random.default_rng(17)
    A = {m: {R: [] for R in RIVALS} for m in ("spread", "shared")}; failed = []; cells = {"spread": [], "shared": []}
    print(f"\n{'advantage of the tool, spread cells':<44}{'subj':>5}{'N':>3}" + "".join(f"{R[:7]:>8}" for R in RIVALS) + "   TOOL adopted (per spread cell)")
    for r, d in data:
        sp = [c for c in d["cells"] if c["mode"] == "spread"]; sh = [c for c in d["cells"] if c["mode"] == "shared"]; cells["spread"] += sp; cells["shared"] += sh
        bad = any(err(c, "TOOL") is None for c in sp)
        if bad:
            failed.append(d["dataset"])
        for m, cc in (("spread", sp), ("shared", sh)):
            for R in RIVALS:
                A[m][R].append(None if (bad and m == "spread") or not cc else adv(cc, R))
        took = " | ".join(", ".join(t["name"] for t in c["forms"]["TOOL"]["terms"]) or "nothing" for c in sp)
        print(f"{r['order']:>3} {r['chooser']:<9} {d['dataset'][:30]:<31}{d['subjects_kept']:>5}{d['N']:>3}" + "".join("    fail" if bad or A["spread"][R][-1] is None else f"{A['spread'][R][-1]:>+8.2f}" for R in RIVALS) + "   " + took)
    S = {m: {R: summary(A[m][R], rng) for R in RIVALS} for m in A}; out["datasets"] = D; out["tool_failed"] = failed; out["spread"] = S["spread"]; out["shared"] = S["shared"]
    for m in ("spread", "shared"):
        print(f"\n{m} cells, over datasets: mean advantage [interval from resampling datasets], datasets with the tool ahead : behind" + (f" (and {len(failed)} where the tool failed, counted behind)" if m == "spread" and failed else ""))
        for R in RIVALS:
            s = S[m][R]
            if s:
                print(f"   TOOL against {R:<7} {s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}]   {s['ahead']} : {s['behind'] + (len(failed) if m == 'spread' else 0)}   of {s['n'] + (len(failed) if m == 'spread' else 0)}")
    allc = cells["spread"] + cells["shared"]; nul = [c for c in allc if c["forms"]["NULLT"]["terms"]]; ad = [c for c in cells["spread"] if c["forms"]["TOOL"]["terms"]]; fam = [c for c in cells["spread"] if any("curves" in t["name"] for t in c["forms"]["TOOL"]["terms"])]
    famadv = [math.log(err(c, "TOOLC") / err(c, "TOOL")) for c in fam if err(c, "TOOLC") is not None and err(c, "TOOL") is not None]
    picks = {}
    for c in cells["spread"]:
        for ch in ("CV", "CVALL"):
            picks.setdefault(ch, {}).setdefault(c["forms"][ch]["picked"], 0); picks[ch][c["forms"][ch]["picked"]] += 1
    out["cells"] = {"spread": len(cells["spread"]), "shared": len(cells["shared"]), "null_adopted": len(nul), "tool_adopted_spread": len(ad), "family_spread": len(fam), "family_advantage": float(np.mean(famadv)) if famadv else None, "picks": picks}
    print(f"\ncells: {len(cells['spread'])} spread, {len(cells['shared'])} shared. The shuffled control adopted a term in {len(nul)} of {len(allc)}. TOOL adopted a term in {len(ad)} of {len(cells['spread'])} spread cells, a family in {len(fam)}"
          + (f" (there, TOOL against TOOLC {np.mean(famadv):+.3f})" if famadv else "") + f".\noutside choosers took, in spread cells: {picks}")
    forms_failed = {f: sum(c["forms"][f]["rmse"] is None for c in allc) for f in CLASSIC + ["OLD", "TOOLC", "TOOL", "NULLT"]}; out["forms_failed"] = forms_failed; print("cells in which a form failed:", {k: v for k, v in forms_failed.items() if v} or "none")

    syn = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(res, "syn", "*.json")))]; out["synthetic"] = []
    print("\nSYNTHETIC WORLD. hit rate outside the window, every system")
    for d in syn:
        a = d["arms"]; t, o = np.array(a["TOOL"]["per_system_outside"]), np.array(a["OLD"]["per_system_outside"]); n = len(t); r2 = np.random.default_rng([17, len(out["synthetic"])]); b = (t - o)[r2.integers(0, n, (2000, n))].mean(1)
        row = {"stream": d["stream"], "mode": d["mode"], "BASE": a["BASE"]["outside"], "OLD": a["OLD"]["outside"], "TOOL": a["TOOL"]["outside"], "diff": float((t - o).mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)),
               "null_terms": [x["name"] for x in a["NULL"]["terms"]], "tool_terms": [x["name"] for x in a["TOOL"]["terms"]], "old_terms": [x["name"] for x in a["OLD"]["terms"]]}
        out["synthetic"].append(row)
        print(f"   {d['stream']:<8}{d['mode']:<7} BASE {row['BASE']:.3f}  OLD {row['OLD']:.3f}  TOOL {row['TOOL']:.3f}  TOOL - OLD {row['diff']:+.3f} [{row['lo']:+.3f}, {row['hi']:+.3f}] | OLD: {'; '.join(row['old_terms']) or 'none'} | TOOL: {'; '.join(row['tool_terms']) or 'none'} | shuffled: {'; '.join(row['null_terms']) or 'none'}")

    # the expectations of PREREG.md, in its order
    def m(R, mode="spread"):
        return S[mode][R]["mean"] if S[mode][R] else float("nan")
    nb = len(failed); sp_n = max(len(cells["spread"]), 1); E = []
    E.append(("E1", "TOOL against ALONE: mean at least +0.25, and ahead in at least 70% of datasets", 0.75, m("ALONE") >= 0.25 and S["spread"]["ALONE"]["ahead"] >= 0.7 * D, f"{m('ALONE'):+.3f}, ahead in {S['spread']['ALONE']['ahead']} of {D}"))
    E.append(("E2", "TOOL against LINE: mean at least +0.25", 0.80, m("LINE") >= 0.25, f"{m('LINE'):+.3f}"))
    E.append(("E3", "TOOL against OLD: mean at least +0.10", 0.70, m("OLD") >= 0.10, f"{m('OLD'):+.3f}"))
    E.append(("E4", "TOOL against CV: mean within 0.15 of zero", 0.45, abs(m("CV")) <= 0.15, f"{m('CV'):+.3f}"))
    E.append(("E5", "TOOL against SCALE: mean below zero", 0.60, m("SCALE") < 0, f"{m('SCALE'):+.3f}"))
    E.append(("E6", "TOOL against SMOOTH: mean above zero", 0.50, m("SMOOTH") > 0, f"{m('SMOOTH'):+.3f}"))
    E.append(("E7", "TOOL against BESTC: mean at most -0.15", 0.65, m("BESTC") <= -0.15, f"{m('BESTC'):+.3f}"))
    E.append(("E8", "TOOL against CVALL: mean at least zero", 0.30, m("CVALL") >= 0, f"{m('CVALL'):+.3f}"))
    E.append(("E9", "the shuffled control adopts a term in at most 5% of all cells", 0.80, len(nul) <= 0.05 * len(allc), f"{len(nul)} of {len(allc)}"))
    E.append(("E10", "TOOL adopts a term in at least 80% of spread cells", 0.50, len(ad) >= 0.8 * sp_n, f"{len(ad)} of {len(cells['spread'])}"))
    E.append(("E11", "TOOL adopts a family in at least 15% of spread cells", 0.55, len(fam) >= 0.15 * sp_n, f"{len(fam)} of {len(cells['spread'])}"))
    E.append(("E11b", "where a family is adopted (at least 3 cells), TOOL against TOOLC: mean above zero", 0.55, None if len(famadv) < 3 else float(np.mean(famadv)) > 0, "not scored: fewer than 3 cells" if len(famadv) < 3 else f"{np.mean(famadv):+.3f} on {len(famadv)} cells"))
    E.append(("E12", "shared cells, TOOL against CV: mean above zero", 0.55, m("CV", "shared") > 0, f"{m('CV', 'shared'):+.3f}"))
    if out["synthetic"]:
        dd = [r["diff"] for r in out["synthetic"]]
        E.append(("E13", "synthetic: TOOL - OLD at least -0.03 in every stream and mode", 0.45, min(dd) >= -0.03, f"lowest {min(dd):+.3f}"))
        E.append(("E14", "synthetic: mean of TOOL - OLD between -0.02 and +0.03", 0.65, -0.02 <= float(np.mean(dd)) <= 0.03, f"{np.mean(dd):+.3f}"))
        E.append(("E15", "synthetic: the shuffled control adopts nothing in every stream and mode", 0.85, all(not r["null_terms"] for r in out["synthetic"]), f"{sum(bool(r['null_terms']) for r in out['synthetic'])} of {len(out['synthetic'])} adopted"))
    print("\nEXPECTATIONS")
    for k, text, p, ok, got in E:
        print(f"   {k:<5}{'not scored' if ok is None else ('HOLDS' if ok else 'FAILS'):<11}p = {p:.2f}  {text}: {got}")
    sc = [e for e in E if e[3] is not None]; print(f"   {sum(bool(e[3]) for e in sc)} of {len(sc)} scored expectations hold; the probabilities given to them sum to {sum(e[2] for e in sc):.2f}" + (f"; the tool failed on {nb} dataset(s): {failed}" if nb else ""))
    out["expectations"] = [{"id": k, "text": t, "p": p, "holds": ok, "got": g} for k, t, p, ok, g in E]; json.dump(out, open(os.path.join(res, "analysis17.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])

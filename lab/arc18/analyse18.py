"""ARC-18: the registered figures and the verdict on each expectation, from the result files alone.

  python3 -s -B analyse18.py <output folder of run18.sh>

For a dataset, a form and a rival, the advantage of the form is the mean over the dataset's cells of one mode of
log(rival's error / the form's error): positive when the form is ahead. The error is the root mean squared error over
the held-out observations (the registered measure); the same is reported for the median absolute error, and the share
of held-out observations within 0.25 is compared by its difference (form minus rival). An error under 0.001 (a
thousandth of the spread of the fleet's window values, the resolution the learner's noise floor allows) is counted as
0.001 before a ratio is taken, so that a dataset whose outcome is an exact function of its inputs cannot move a mean
without bound (one form at the floor against a rival at 0.5 still reads 6.2). The dataset is the unit: means over datasets, an interval from resampling datasets (2,000
draws, the 2.5% and 97.5% points, one fixed seed for every comparison), and the number of datasets on each side.
BESTC is the best classical form in each cell for the measure at hand, chosen with the answers in hand. In part B the main figure is the lower
of two means: T18's advantage against CV, and its advantage against the strongest single classical form, which is the
one of the five with the lowest mean advantage for T18 over these datasets.
Failures. A dataset where the form compared (T18 unless said) failed in a cell of the mode, or where the harness itself
failed, has no value: it is left out of the means and counted behind in every count. Where a rival failed in a cell,
that cell is left out of that dataset's mean for that rival. Differences under 1e-6 are level. A part with fewer than
8 datasets in has no verdict: its expectations are printed and marked as not scored.
A control cell where the control failed is in neither the count of cells that kept the line nor its base. A control
is counted by its choice: the kind its evidence took (T18n) or its evidence with the level left free took (T18fn), also
where the whole-fleet fit of that kind then failed and the line made the predictions. The kinds T18 and T18f "took"
are the kinds that made their predictions.
After each part's tables come the records of the fits behind them: how many whole-fleet fits and how many of the
cross-fits that decide the kind reached the cap on cycles, which candidate kinds failed and were left out, from which
start the kept cross-fits came, in how many cross-fits the straight line was moved to another optimum, and in how many
cells the evidence with the level left free picks another kind than the evidence."""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

TIE = 1e-6; MIN_DATASETS = 8; RES = 1e-3
CLASSIC_A = ["ALONE", "LINE", "MEAN", "MEANF", "SCALE", "SCALEF", "SMOOTH"]; CLASSIC_B = ["OWN", "WITHIN", "RC", "ADD", "GAMM"]
RIVALS_A = ["SMOOTH", "MEAN", "LINE", "ALONE", "CV", "BESTC", "TOOL", "TOOLC", "T18line", "T18curve", "T18d0"]; RIVALS_B = CLASSIC_B + ["CV", "BESTC", "OLD", "T18l", "T18a", "T18s", "T18f", "T18d0", "T18n"]
# the probability given to each expectation before the run (PREREG.md, section 6)
PROB = {"A1": 0.80, "A2": 0.70, "A3": 0.85, "A4": 0.80, "A5": 0.85, "A6": 0.60, "A7": 0.75, "A8": 0.80, "A9": 0.65, "A10": 0.55, "B1": 0.40, "B2": 0.12, "B3": 0.40, "B4": 0.30, "B5": 0.08, "B6": 0.50, "B7": 0.75, "B8": 0.75, "B9": 0.85, "B10": 0.65, "B11": 0.40, "B12": 0.45, "B13": 0.75, "B14": 0.70, "B15": 0.07, "B16": 0.85, "B17": 0.45}


def val(cell, form, what, classic):
    if form == "BESTC":
        v = [cell["forms"][f][what] for f in classic if cell["forms"].get(f, {}).get("rmse") is not None]
        return (max(v) if what == "hit" else min(v)) if v else None
    f = cell["forms"].get(form)
    return None if f is None or f.get("rmse") is None else f[what]


def adv(cells, rival, of, what, classic):
    """the mean over the cells where both ran of log(rival / form) for an error, or of form minus rival for the share within
    tolerance; None when the form failed in a cell or no cell has both"""
    if not cells or any(val(c, of, what, classic) is None for c in cells):
        return None
    v = [(val(c, of, what, classic) - val(c, rival, what, classic)) if what == "hit" else math.log(max(val(c, rival, what, classic), RES) / max(val(c, of, what, classic), RES)) for c in cells if val(c, rival, what, classic) is not None]
    return float(np.mean(v)) if v else None


def summary(vals, lost):
    """every summary resamples with the same seed, so a comparison printed twice carries the same interval"""
    v = np.array([x for x in vals if x is not None]); n = len(v); rng = np.random.default_rng(18)
    if n == 0:
        return {"n": 0, "mean": None, "lo": None, "hi": None, "ahead": 0, "behind": lost, "level": 0, "of": lost}
    b = v[rng.integers(0, n, (2000, n))].mean(1)
    return {"n": n, "mean": float(v.mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)), "ahead": int((v > TIE).sum()), "behind": int((v < -TIE).sum()) + lost, "level": int((np.abs(v) <= TIE).sum()), "of": n + lost}


def fmt(s):
    return "      none" if s["mean"] is None else f"{s['mean']:+.3f} [{s['lo']:+.3f}, {s['hi']:+.3f}] {s['ahead']}:{s['behind']} of {s['of']}"


def part(res, label, rivals, classic):
    """tables of one part; returns the datasets and a function giving the summary of any comparison"""
    pool = json.load(open(os.path.join(res, "pool.json"))); rows = pool["candidates"]; counts = {s: sum(r["status"] == s for r in rows) for s in ("in", "not eligible", "dropped", "harness failed")}
    print(f"\nPART {label}. {len(rows)} candidates: " + ", ".join(f"{v} {k}" for k, v in counts.items()) + f"; read from a stopped start of this run and not fitted again: {sum(bool(r.get('read_from_a_stopped_run')) for r in rows)}")
    for r in rows:
        if r["status"] != "in":
            print(f"   {r['order']:>3} {r['chooser']:<8} {r['package']}/{r['item']}: {r['status']} ({r.get('detail', '')})")
    data = [(r, json.load(open(os.path.join(res, "real", r["result"])))) for r in rows if r["status"] == "in"]; nh = counts["harness failed"]

    def comp(rival, of="T18", mode="spread", what="rmse"):
        vals = [adv([c for c in d["cells"] if c["mode"] == mode], rival, of, what, classic) for _, d in data]
        lost = nh + sum(1 for (_, d), v in zip(data, vals) if v is None and any(val(c, of, what, classic) is None for c in d["cells"] if c["mode"] == mode))
        return summary(vals, lost), vals
    print(f"\n{'advantage of T18 on RMSE, spread cells':<40}{'subj':>5}{'N':>3}" + "".join(f"{r[:8]:>9}" for r in rivals) + "   T18 took (per spread cell)")
    for r, d in data:
        sp = [c for c in d["cells"] if c["mode"] == "spread"]; line = ""
        for rv in rivals:
            a = adv(sp, rv, "T18", "rmse", classic); line += "     none" if a is None else f"{a:>+9.2f}"
        print(f"{d['dataset'][:39]:<40}{d['subjects_kept']:>5}{d['N']:>3}{line}   " + " | ".join(str(c["forms"]["T18"].get("info", {}).get("kind")) for c in sp))
    for mode in ("spread", "shared"):
        print(f"\n{label}, {mode} cells: T18 against each rival (mean over datasets [interval] ahead:behind)")
        print(f"   {'rival':<9}{'RMSE (registered)':<38}{'median absolute error':<38}share within 0.25, T18 minus rival")
        for rv in rivals:
            print(f"   {rv:<9}" + "".join(f"{fmt(comp(rv, 'T18', mode, w)[0]):<38}" for w in ("rmse", "median", "hit")))
        shares = {}
        for f in ["T18"] + [r for r in rivals if r != "BESTC"]:  # the mean over datasets of the mean over the cells where the form ran
            per = [[val(c, f, "hit", classic) for c in d["cells"] if c["mode"] == mode and val(c, f, "hit", classic) is not None] for _, d in data]; per = [float(np.mean(x)) for x in per if x]
            if per:
                shares[f] = float(np.mean(per))
        print("   mean share within 0.25: " + "  ".join(f"{f} {v:.3f}" for f, v in shares.items()))
    fits = [(f, c["forms"][f]) for _, d in data for c in d["cells"] for f in c["forms"] if f.startswith("T18") or f in ("GAMM", "RC")]; ran = [(f, r) for f, r in fits if r.get("rmse") is not None]
    names = sorted({f for f, _ in fits}); lost = {}
    for f, r in ran:
        for k in r.get("info", {}).get("failed", []):
            lost[f"{f}: {k}"] = lost.get(f"{f}: {k}", 0) + 1
    print(f"\n{label}, the fits: " + "; ".join(f"{f} ran in {sum(g == f for g, _ in ran)} of {sum(g == f for g, _ in fits)} cells, {sum(bool(r['info'].get('capped')) for g, r in ran if g == f)} at the cap" for f in names))
    print(f"   candidate kinds left out after a failed fit: {lost or 'none'}; cross-fits in which the straight line was moved to another optimum: " + ", ".join(f"{f} {sum(r['info'].get('line_moved_in_folds', 0) for g, r in ran if g == f)}" for f in names if f.startswith("T18")))
    chose = [r["info"] for f, r in ran if f == "T18"]; frm = {}
    for i in chose:
        for k, v in i.get("cross_fits_kept_from", {}).items():
            frm[k] = frm.get(k, 0) + v
    print(f"   T18's cross-fits: {sum(i.get('cross_fits_at_cap', 0) for i in chose)} at the cap; kept from {frm or 'none'}; cells where the evidence with the level left free picks another kind: {sum(i.get('kind_by_level_free') != i.get('kind_by_evidence') for i in chose)} of {len(chose)}")
    for r, d in data:
        for key in ("cells_failed", "cells_dropped"):
            if d.get(key):
                print(f"   {d['dataset']}: {key.replace('_', ' ')} {d[key]}")
    return data, comp, counts


def verdicts(E, scored, out, label):
    print(f"\nEXPECTATIONS, part {label}" + ("" if scored else f" (fewer than {MIN_DATASETS} datasets in: printed, not scored)"))
    for k, (text, value, holds) in E.items():
        print(f"   {k:<4} p {PROB[k]:.2f}  {'not scored' if not scored or holds is None else 'HOLDS' if holds else 'FAILS':<10} {text}: {value}")
    if scored:
        got = [k for k, e in E.items() if e[2] is not None]; out[f"expectations_{label}"] = {k: {"p": PROB[k], "holds": E[k][2], "value": E[k][1]} for k in E}
        print(f"   held {sum(bool(E[k][2]) for k in got)} of {len(got)}; expected from the probabilities {sum(PROB[k] for k in got):.2f}; Brier score {np.mean([(PROB[k] - float(bool(E[k][2]))) ** 2 for k in got]):.3f}")


def main(O):
    out = {}
    pl = os.path.join(O, "planted.json")
    if os.path.exists(pl):
        p = json.load(open(pl)); out["planted"] = p["checks"]; print("PLANTED CHECK: " + "; ".join(f"{'pass' if v else 'FAIL'} {k}" for k, v in p["checks"].items()))

    # part A
    data, comp, counts = part(os.path.join(O, "one"), "A (one input)", RIVALS_A, CLASSIC_A); out["A"] = {"pool": counts, "datasets": len(data)}
    g = lambda *a, **k: comp(*a, **k)[0]  # noqa: E731
    m = lambda s: s["mean"]  # noqa: E731
    ok = lambda s, test: None if s["mean"] is None else bool(test(s["mean"]))  # noqa: E731
    sm, tl, mn, cv, d0, ln, sh, hit = g("SMOOTH"), g("TOOL"), g("MEAN"), g("CV"), g("T18d0"), g("T18line"), g("SMOOTH", mode="shared"), g("SMOOTH", what="hit")
    out["A"].update({k: v for k, v in (("vs_SMOOTH", sm), ("vs_TOOL", tl), ("vs_MEAN", mn), ("vs_CV", cv), ("vs_T18d0", d0), ("vs_T18line", ln), ("shared_vs_SMOOTH", sh), ("hit_minus_SMOOTH", hit))})
    EA = {"A1": ("T18 against SMOOTH at least -0.10 (the repair is sound)", fmt(sm), ok(sm, lambda x: x >= -0.10)), "A2": ("T18 against SMOOTH within 0.10 either way", fmt(sm), ok(sm, lambda x: abs(x) <= 0.10)),
          "A3": ("T18 against the ARC-17 learner (TOOL) at least +0.15", fmt(tl), ok(tl, lambda x: x >= 0.15)), "A4": ("T18 against MEAN above 0", fmt(mn), ok(mn, lambda x: x > 0)),
          "A5": ("T18 against the classical chooser CV above 0", fmt(cv), ok(cv, lambda x: x > 0)), "A6": ("share within 0.25, T18 minus SMOOTH, above 0", fmt(hit), ok(hit, lambda x: x > 0)),
          "A7": ("T18 against T18 without drift above 0", fmt(d0), ok(d0, lambda x: x > 0)), "A8": ("T18 against its straight line only at least +0.10", fmt(ln), ok(ln, lambda x: x >= 0.10)),
          "A9": ("shared cells: T18 against SMOOTH at least -0.10", fmt(sh), ok(sh, lambda x: x >= -0.10)), "A10": ("T18 ahead of SMOOTH on more datasets than behind", f"{sm['ahead']}:{sm['behind']}", None if sm["mean"] is None else sm["ahead"] > sm["behind"])}
    verdicts(EA, len(data) >= MIN_DATASETS, out, "A")

    # part B
    data, comp, counts = part(os.path.join(O, "multi"), "B (several inputs)", RIVALS_B, CLASSIC_B); out["B"] = {"pool": counts, "datasets": len(data)}
    g = lambda *a, **k: comp(*a, **k)[0]  # noqa: E731
    single = {f: g(f) for f in CLASSIC_B}; have = {f: s for f, s in single.items() if s["mean"] is not None}; strongest = min(have, key=lambda f: have[f]["mean"]) if have else None
    gm, cv, ts, od, wi, hit, sl, d0 = g("GAMM"), g("CV"), g("T18s"), g("OLD"), g("WITHIN", mode="shared"), g("CV", what="hit"), g("T18l", of="T18s"), g("T18d0")
    main_fig = None if strongest is None or cv["mean"] is None else min(cv["mean"], have[strongest]["mean"])
    cells = [c for _, d in data for c in d["cells"]]; chose = lambda c, f, key: c["forms"][f].get("info", {}).get(key, c["forms"][f].get("info", {}).get("kind"))  # noqa: E731
    ctrl = [chose(c, "T18n", "kind_by_evidence") for c in cells if c["forms"].get("T18n", {}).get("rmse") is not None]; kept = sum(k == "line" for k in ctrl)
    ctrlf = [chose(c, "T18fn", "kind_by_level_free") for c in cells if c["forms"].get("T18fn", {}).get("rmse") is not None]; keptf = sum(k == "line" for k in ctrlf); lf = g("T18f")
    tookf = [c["forms"]["T18f"].get("info", {}).get("kind") for c in cells if c["mode"] == "spread" and c["forms"].get("T18f", {}).get("rmse") is not None]
    took = [c["forms"]["T18"].get("info", {}).get("kind") for c in cells if c["mode"] == "spread" and c["forms"]["T18"].get("rmse") is not None]; other = sum(k != "line" for k in took)
    kinds = {}
    for k in took:
        key = "line" if k == "line" else "additive" if k == "additive" else "curve of one input" if k and k.startswith("f(x") else "curve of a combined argument"; kinds[key] = kinds.get(key, 0) + 1
    print(f"\nB: the strongest single classical form is {strongest}; main figure (the lower of T18 against CV and against {strongest}): " + ("none" if main_fig is None else f"{main_fig:+.3f}"))
    clear = None if main_fig is None else bool(cv["lo"] > 0 and have[strongest]["lo"] > 0)
    print("B: clearly ahead (the 95% intervals against CV and against " + str(strongest) + " both above 0): " + ("none" if clear is None else "yes" if clear else "no"))
    print(f"B: kinds T18 took in spread cells: {kinds}; the control's evidence kept the line in {kept} of {len(ctrl)} cells, shared and spread (by fleet size: " + ", ".join(f"{d['subjects_kept']} subjects {sum(c['forms'].get('T18n', {}).get('rmse') is not None and chose(c, 'T18n', 'kind_by_evidence') == 'line' for c in d['cells'])}/{sum(c['forms'].get('T18n', {}).get('rmse') is not None for c in d['cells'])}" for _, d in data) + f"); T18s against T18l: {fmt(sl)}")
    print(f"B: with the level left free (T18f): the control's evidence kept the line in {keptf} of {len(ctrlf)} cells; T18f took a kind other than the line in {sum(k != 'line' for k in tookf)} of {len(tookf)} spread cells; T18 against T18f: {fmt(lf)}")
    out["B"].update({"strongest_single": strongest, "main_figure": main_fig, "vs_GAMM": gm, "vs_CV": cv, "vs_T18s": ts, "vs_OLD": od, "shared_vs_WITHIN": wi, "hit_minus_CV": hit, "T18s_vs_T18l": sl, "vs_T18d0": d0, "clearly_ahead": clear, "kinds": kinds, "control_kept": [kept, len(ctrl)], "control_kept_level_free": [keptf, len(ctrlf)], "vs_T18f": lf, "singles": single})
    EB = {"B1": ("T18 against GAMM above 0", fmt(gm), ok(gm, lambda x: x > 0)), "B2": ("T18 against GAMM at least +0.10", fmt(gm), ok(gm, lambda x: x >= 0.10)), "B3": ("T18 against the classical chooser CV above 0", fmt(cv), ok(cv, lambda x: x > 0)),
          "B4": ("main figure above 0 (T18 ahead of the classical rivals)", "none" if main_fig is None else f"{main_fig:+.3f}", None if main_fig is None else main_fig > 0),
          "B5": ("T18 against T18s at least +0.03 (the search for combined arguments pays)", fmt(ts), ok(ts, lambda x: x >= 0.03)), "B6": ("T18 against T18s at most -0.03 (it costs)", fmt(ts), ok(ts, lambda x: x <= -0.03)),
          "B7": ("T18s against T18l above 0 (curves of single inputs pay)", fmt(sl), ok(sl, lambda x: x > 0)), "B8": ("the control's evidence keeps the line in at least 95% of the cells where it ran, shared and spread", f"{kept} of {len(ctrl)}", None if not ctrl else kept >= 0.95 * len(ctrl)),
          "B9": ("T18 against the ARC-17 learner (OLD) above 0", fmt(od), ok(od, lambda x: x > 0)), "B10": ("T18 takes a kind other than the line in at least half of the spread cells", f"{other} of {len(took)}", None if not took else other >= 0.5 * len(took)),
          "B11": ("share within 0.25, T18 minus CV, above 0", fmt(hit), ok(hit, lambda x: x > 0)), "B12": ("shared cells: T18 against WITHIN above 0", fmt(wi), ok(wi, lambda x: x > 0)),
          "B13": ("the strongest single classical form is a smoother (ADD or GAMM)", str(strongest), None if strongest is None else strongest in ("ADD", "GAMM")),
          "B14": ("T18 against T18 without drift above 0", fmt(d0), ok(d0, lambda x: x > 0)), "B15": ("clearly ahead: the 95% intervals against CV and against the strongest single form both above 0", "none" if clear is None else "yes" if clear else "no", clear),
          "B16": ("with the level left free the control's evidence keeps the line in at least 95% of the cells where it ran", f"{keptf} of {len(ctrlf)}", None if not ctrlf else keptf >= 0.95 * len(ctrlf)),
          "B17": ("T18 against T18f (the choice by the evidence with the level left free) above 0", fmt(lf), ok(lf, lambda x: x > 0))}
    verdicts(EB, len(data) >= MIN_DATASETS, out, "B")
    json.dump(out, open(os.path.join(O, "analysis18.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

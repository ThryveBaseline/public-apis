"""ARC-16: figures added to RESULTS.md after an audit of its draft. python3 -s -B audit16.py <analysis16.json>

Not registered. Written after the registered outcome, the descriptive summaries and post-hoc 1 had been read, and
after a reader given the draft of RESULTS.md and the outputs had listed where its wording outran them. It does
arithmetic on analysis16.json and runs nothing: no stream is built, no tool is run, no prediction is read. Every
interval it prints is one that analyse16.py computed in the registered run (2,000 bootstrap draws over systems,
2.5% and 97.5%) and stored without printing, except the lines marked "rough", which combine stored cell intervals
as if the cells were independent. Hit rates are on the second half of each stream, as in score16.py."""
import json
import sys

import score16 as SC

T = 14.7


def iv(v):
    return f"{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]"


def ci(c, key, where="out"):
    return iv(c["g"]["diff_" + where][key])


def rough(cs, key, where="out"):
    """pooled mean over systems, with the cells' stored intervals combined as if independent"""
    n = sum(c["n"] for c in cs); m = sum(c["n"] * c["g"]["diff_" + where][key][0] for c in cs) / n
    var = sum((c["n"] / n) ** 2 * ((c["g"]["diff_" + where][key][2] - c["g"]["diff_" + where][key][1]) / 3.92) ** 2 for c in cs)
    return m, var


def rough_iv(m, var):
    return f"{m:+.3f}, rough interval [{m - 1.96 * var ** 0.5:+.3f}, {m + 1.96 * var ** 0.5:+.3f}]"


def short(k):
    return k[4:] if k[:1] == "b" and k[3:4] == "_" else k


def main(path):
    A = json.load(open(path)); S = A["streams"]; d = SC.d; wmean = SC.wmean
    cohort = {s["name"]: s.get("cohort") for s in A["meta"]["streams"]}; out_cohort = cohort["BLINDe"]
    sm = [(sn, m) for sn in S for m in S[sn]]; blind_sm = [x for x in sm if x[0].startswith("BLIND")]
    lab_all = SC.cells(A, SC.LAB + ["BEYOND", "COVERlo", "COVERhi"]); lab = SC.cells(A, SC.LAB); B = SC.cells(A, blind=True)

    def grp(sn, m, k):
        return S[sn][m]["groups"][k]

    def gi(sn, m, k, key, where="out"):
        return iv(grp(sn, m, k)["diff_" + where][key])

    print("A. E12b cell by cell (blind, not in the menu, class curve, covered): NAME - SYM | LEARN - SYM | inside the window, NAME - LEARN")
    e12b = [c for c in B if c["menu"] == "no" and c["curve"] == "curve" and c["covered"]]; labc = [c for c in e12b if cohort[c["stream"]] != out_cohort]
    for c in sorted(e12b, key=lambda c: d(c, "NAME", "SYM")):
        print(f"   {c['stream']} {c['mode']:<7}{short(c['kind']):<26}n {c['n']:>3} | {ci(c, 'NAME-SYM')} | {ci(c, 'LEARN-SYM')} | {ci(c, 'NAME-LEARN', 'in')}")
    for nm, cs in (("every cohort", e12b), ("lab cohort", labc), ("lab cohort, windows spread", [c for c in labc if c["mode"] == "spread"])):
        print(f"   {nm}: NAME ahead of SYM in {sum(d(c, 'NAME', 'SYM') > 0 for c in cs)} of {len(cs)} cells; interval above zero in {sum(c['g']['diff_out']['NAME-SYM'][1] > 0 for c in cs)}, below zero in {sum(c['g']['diff_out']['NAME-SYM'][2] < 0 for c in cs)}")
    print(f"   every cohort, {len(e12b)} cells: NAME - SYM {rough_iv(*rough(e12b, 'NAME-SYM'))}")
    print(f"   lab cohort, {len(labc)} cells: NAME - SYM {rough_iv(*rough(labc, 'NAME-SYM'))}")
    for nm, drop in (("the polariser law taken out (post-hoc 1)", ("malus_polariser",)), ("the polariser and the lattice-shear laws taken out", ("malus_polariser", "frenkel_lattice_shear"))):
        cs = [c for c in e12b if short(c["kind"]) not in drop]; cl = [c for c in cs if cohort[c["stream"]] != out_cohort]
        print(f"   {nm}: every cohort {len(cs)} cells {wmean(cs, lambda c: d(c, 'NAME', 'SYM')):+.3f}; lab cohort {len(cl)} cells {wmean(cl, lambda c: d(c, 'NAME', 'SYM')):+.3f}")

    print("\nB. E8 with LEARN among the single arms (every system, outside): ALL | LEARN | best of INV, INV24, NAME | ALL - that | ALL - best of the four")
    t3 = []; t4 = []
    for sn, m in sm:
        if sn in SC.LAB + ["BEYOND", "COVERlo", "COVERhi"]:
            g = grp(sn, m, "all"); b3 = max(g[a]["out"] for a in ("INV", "INV24", "NAME")); b4 = max(b3, g["LEARN"]["out"]); t3.append(g["ALL"]["out"] - b3); t4.append(g["ALL"]["out"] - b4)
            print(f"   {sn:<10}{m:<7} {g['ALL']['out']:.3f} | {g['LEARN']['out']:.3f} | {b3:.3f} | {t3[-1]:+.3f} | {t4[-1]:+.3f}")
    print(f"   registered comparison (three arms): mean {SC.mean(t3):+.3f}; without the largest margin {(sum(t3) - max(t3)) / (len(t3) - 1):+.3f}")
    print(f"   with LEARN: short by more than 0.03 in {sum(t < -0.03 for t in t4)} of {len(t4)}; mean {SC.mean(t4):+.3f}")
    bt = []
    for sn, m in blind_sm:
        g = grp(sn, m, "all"); bt.append(g["ALL"]["out"] - max(g[a]["out"] for a in ("INV", "INV24", "NAME", "LEARN")))
    print(f"   blind streams, ALL - best of INV, INV24, NAME, LEARN: mean {SC.mean(bt):+.3f}")

    print("\nC. What naming cost: NAME - LEARN, outside | inside the window")
    for sn, m in (("COVERlo", "spread"), ("COVER", "spread"), ("COVER", "shared")):
        for k in ("exp_ratio", "sin_diff", "lorentz_diff", "hill4_ratio", "missing", "all"):
            print(f"   {sn:<8}{m:<7}{k:<13} {gi(sn, m, k, 'NAME-LEARN')} | {gi(sn, m, k, 'NAME-LEARN', 'in')}")
    mc = [c for c in lab_all if c["menu"] == "menu" and c["covered"]]; three = [c for c in mc if c["stream"] == "COVERlo" and c["mode"] == "spread" and d(c, "NAME", "LEARN") < -0.3]; rest = [c for c in mc if c not in three]
    print(f"   lab cells with the law in the menu and covered: {len(mc)} cells {wmean(mc, lambda c: d(c, 'NAME', 'LEARN')):+.3f}; the {len(three)} cells of COVERlo spread {wmean(three, lambda c: d(c, 'NAME', 'LEARN')):+.3f}; the other {len(rest)} {wmean(rest, lambda c: d(c, 'NAME', 'LEARN')):+.3f}")
    for c in B:
        if c["g"]["diff_out"]["NAME-LEARN"][2] < 0 and d(c, "NAME", "LEARN") <= -0.05:
            print(f"   blind cell with NAME below LEARN by 0.05 or more, interval below zero: {c['stream']} {c['mode']} {short(c['kind'])} (menu {c['menu']}, {c['curve']}) {ci(c, 'NAME-LEARN')} | {ci(c, 'NAME-LEARN', 'in')}")

    print("\nD. The record behind those losses: curves adopted and dropped, names offered (curve; cross-fitted evidence of the curve; formula; its evidence; agreement of formula and curve; taken)")
    for sn, m, kinds in (("COVERlo", "spread", ("exp_ratio", "sin_diff", "hill4_ratio", "lorentz_diff")), ("BLINDc", "spread", ("b51_herd_immunity_threshold",))):
        print(f"   {sn} {m}")
        for a in ("LEARN", "NAME"):
            r = S[sn][m]["arms"][a]
            print(f"     {a} adopted " + ", ".join(f"{x['at']}: {x['curve']} ({x['crossfitted']:.1f})" for x in r["adopted"]) + " | dropped " + (", ".join(f"{x['at']}: {x['curve']}" for x in r["dropped"]) or "none"))
        for x in S[sn][m]["arms"]["NAME"]["named"]:
            print(f"     NAME at {x['at']}: {x['curve']:<12} {x['crossfitted']:>6.1f}  {x['formula']:<26} {x['formula evidence']:>6.1f}  {x['agreement']:.3f}  {'taken' if x['taken'] else 'not taken'}")
        for k in kinds:
            g = grp(sn, m, k); rt = S[sn][m]["right"].get(k, {})
            print(f"     {short(k)}: outside BASE {g['BASE']['out']:.3f} SYM {g['SYM']['out']:.3f} LEARN {g['LEARN']['out']:.3f} NAME {g['NAME']['out']:.3f}; curve at the end and its agreement with the true term, library out: "
                  + "; ".join(f"{a} {rt[a]['curve']}" + (f" ~ {rt[a]['formula']}" if rt[a].get("named") else "") + f" {rt[a]['box_rem']:.3f}" for a in ("LEARN", "NAME") if rt.get(a)))

    print("\nE. BEYOND: LEARN - BASE on the kinds with a term, by kind; ALL - BASE over every system")
    for m in S["BEYOND"]:
        print(f"   {m:<7} kinds with a term {gi('BEYOND', m, 'missing', 'LEARN-BASE')}; every system, ALL - BASE {gi('BEYOND', m, 'all', 'ALL-BASE')}")
        for k, r in A["classes"]["table"]["BEYOND"].items():
            print(f"      {k:<17} class {r['class_curve']:<6} (one curve holds {r['curve']:.3f})  {gi('BEYOND', m, k, 'LEARN-BASE')}")

    bu = sorted(S[sn][m]["arms"]["LNULL"]["best_unadopted"] for sn, m in sm); h = len(bu) // 2
    print(f"\nF. The shuffled control's best evidence in each of {len(bu)} streams and modes: middle values {bu[h - 1]:.1f} and {bu[h]:.1f}, median {(bu[h - 1] + bu[h]) / 2:.1f}, largest {bu[-1]:.1f}")

    print("\nG. The class split and each arm (gain over BASE outside, mean over systems)")
    yes = [c for c in B if c["curve"] == "curve" and c["covered"]]; nob = [c for c in B if c["curve"] == "beyond"]
    for nm, cs in (("class curve, covered", yes), ("class beyond", nob), ("class curve, covered, lab cohort", [c for c in yes if cohort[c["stream"]] != out_cohort])):
        print(f"   {nm} ({len(cs)} cells): " + "  ".join(f"{a} {wmean(cs, lambda c: d(c, a, 'BASE')):+.3f}" for a in ("SYM", "LEARN", "NAME", "ALL")))
    print("   cells of the first row gaining +0.10 or more: " + "  ".join(f"{a} {sum(d(c, a, 'BASE') >= 0.10 for c in yes)}" for a in ("SYM", "LEARN", "NAME", "ALL")) + f" of {len(yes)}")
    print(f"   the first row, NAME - BASE {rough_iv(*rough(yes, 'NAME-BASE'))}")

    print("\nH. NAME against SYM on the blind laws")
    for nm, cs in (("56 cells", B), ("lab cohort", [c for c in B if cohort[c["stream"]] != out_cohort])):
        print(f"   {nm}: NAME behind in {sum(d(c, 'NAME', 'SYM') < 0 for c in cs)}, ahead in {sum(d(c, 'NAME', 'SYM') > 0 for c in cs)}, level in {sum(d(c, 'NAME', 'SYM') == 0 for c in cs)} of {len(cs)}; interval below zero in {sum(c['g']['diff_out']['NAME-SYM'][2] < 0 for c in cs)}, above in {sum(c['g']['diff_out']['NAME-SYM'][1] > 0 for c in cs)}")
    for sn, m in blind_sm:
        print(f"   {sn} {m:<7} every system: NAME - SYM {gi(sn, m, 'all', 'NAME-SYM')}")
    for nm, sel in (("lab cohort, 8 streams and modes", [x for x in blind_sm if cohort[x[0]] != out_cohort]), ("outside cohort, 2", [x for x in blind_sm if cohort[x[0]] == out_cohort])):
        print(f"   {nm}, every system, outside, mean: " + "  ".join(f"{a} {SC.mean(grp(sn, m, 'all')[a]['out'] for sn, m in sel):.3f}" for a in ("BASE", "SYM", "LEARN", "NAME", "ALL")))

    tk = [(sn, m, x) for sn, m in sm for x in S[sn][m]["arms"]["NAME"].get("named", []) if x["taken"]]; low = min(tk, key=lambda t: t[2]["agreement"])
    print(f"\nJ. Names taken by NAME over the run: {len(tk)}. Agreement of formula and curve below 0.8 in {sum(t[2]['agreement'] < 0.8 for t in tk)}, below 0.9 in {sum(t[2]['agreement'] < 0.9 for t in tk)}, below 0.95 in {sum(t[2]['agreement'] < 0.95 for t in tk)}")
    print(f"   taken while the curve's own cross-fitted evidence was below the threshold of {T}: {sum(t[2]['crossfitted'] < T for t in tk)}")
    print(f"   lowest agreement of a name taken: {low[2]['agreement']:.3f} ({low[0]} {low[1]}, search {low[2]['at']}, {low[2]['curve']} named {low[2]['formula']}; formula evidence {low[2]['formula evidence']:.1f}, curve cross-fitted {low[2]['crossfitted']:.1f})")

    print("\nK. Cells and groups the text leans on")
    def find(kind, mode):
        return [c for c in B + lab_all if short(c["kind"]) == kind and c["mode"] == mode]
    for kind, mode, key in (("rectified_carrier", "spread", "NAME-SYM"), ("rectified_carrier", "spread", "NAME-BASE"), ("rectified_carrier", "shared", "NAME-BASE"), ("switched_gain", "spread", "NAME-BASE"),
                            ("frenkel_lattice_shear", "shared", "NAME-SYM"), ("frenkel_lattice_shear", "spread", "NAME-SYM"), ("direct_gap_absorptance", "shared", "NAME-BASE"), ("quantum_oscillation", "shared", "NAME-BASE")):
        for c in find(kind, mode):
            print(f"   {c['stream']} {mode:<7}{kind:<24}{key:<10} {ci(c, key)}")
    cur = [c for c in lab if c["curve"] == "curve"]; sh = [c for c in cur if c["mode"] == "shared"]; cov = [c for c in sh if c["covered"]]; unc = [c for c in sh if c["uncovered"]]
    (mc_, vc), (mu, vu) = rough(cov, "LEARN-BASE"), rough(unc, "LEARN-BASE")
    print(f"   E5c: covered {mc_:+.3f}, not covered {mu:+.3f}; difference {rough_iv(mc_ - mu, vc + vu)}")
    for nm, cs in (("covered", cov), ("not covered", unc)):
        for c in cs:
            print(f"      shared, {nm}: {c['stream']:<10}{c['kind']:<13} LEARN - BASE {ci(c, 'LEARN-BASE')}")
    nmc = [c for c in unc if c["menu"] == "menu"]
    print(f"   E7d (law in the menu, not covered, shared): NAME - SYM {rough_iv(*rough(nmc, 'NAME-SYM'))}")
    for c in nmc:
        print(f"      {c['stream']:<10}{c['kind']:<13} NAME - SYM {ci(c, 'NAME-SYM')} | LEARN - SYM {ci(c, 'LEARN-SYM')}")
    hard = [c for c in B if c["curve"] in ("near", "beyond") and c["uncovered"]]
    print(f"   blind cells of class near or beyond, not covered ({len(hard)}): interval below zero for LEARN - BASE in {sum(c['g']['diff_out']['LEARN-BASE'][2] < 0 for c in hard)}, for NAME - BASE in {sum(c['g']['diff_out']['NAME-BASE'][2] < 0 for c in hard)}")
    for c in hard:
        print(f"      {c['stream']} {c['mode']:<7}{short(c['kind']):<28} LEARN - BASE {ci(c, 'LEARN-BASE')} | NAME - BASE {ci(c, 'NAME-BASE')}")

    pr = [(sn, m) for sn, m in sm if sn != "NONE" and grp(sn, m, "language")["n"]]
    vals = [grp(sn, m, "language")["diff_out"]["LEARN-BASE"][0] for sn, m in pr]; w = min(pr, key=lambda x: grp(x[0], x[1], "language")["diff_out"]["LEARN-BASE"][0])
    print(f"\nL. Kinds with no missing term, LEARN - BASE outside, every stream and mode that has laws ({len(pr)}): mean {SC.mean(vals):+.3f}; worst {w[0]} {w[1]} {gi(w[0], w[1], 'language', 'LEARN-BASE')}")
    for sn, m in pr:
        v = grp(sn, m, "language")["diff_in"]["LEARN-BASE"]
        if v[2] < 0:
            print(f"   inside the window, interval below zero: {sn} {m} {iv(v)}")

    sec = {a: sum(S[sn][m]["sec"].get(a, 0) for sn, m in sm) for a in ("BASE", "GIVEN", "ORC", "LNULL", "LEARN", "NAME", "INV", "INV24", "ALL")}; r = [S[sn][m]["sec"]["LEARN"] / S[sn][m]["sec"]["INV"] for sn, m in sm]
    print(f"\nM. Cost. Seconds by arm: " + ", ".join(f"{a} {v:.0f}" for a, v in sec.items()) + f"; total {sum(sec.values()):.0f}")
    print(f"   LEARN / INV: {sec['LEARN'] / sec['INV']:.2f} over the run; by stream and mode from {min(r):.2f} to {max(r):.2f}, above 1 in {sum(x > 1 for x in r)} of {len(r)}; blind streams {sum(S[sn][m]['sec']['LEARN'] for sn, m in blind_sm) / sum(S[sn][m]['sec']['INV'] for sn, m in blind_sm):.2f}")
    print(f"   LEARN / (INV + INV24), the two searches SYM is chosen from: {sec['LEARN'] / (sec['INV'] + sec['INV24']):.2f}")

    print("\nN. sat_sum (COMPOSITE): agreement of LEARN's curve with the true term, library left in | library out; LEARN - BASE outside; the menu arms' terms")
    for m in S["COMPOSITE"]:
        rt = S["COMPOSITE"][m]["right"]["sat_sum"]["LEARN"]
        print(f"   {m:<7} {rt['curve']}: {rt['box']:.3f} | {rt['box_rem']:.3f}; {gi('COMPOSITE', m, 'sat_sum', 'LEARN-BASE')}; INV adopted " + ", ".join(f"{x['at']}: {list(x['members'])[0]}" for x in S["COMPOSITE"][m]["arms"]["INV"]["menu_adopted"]))

    print("\nO. The lattice-shear law and the menu (BLINDb): terms the menu arm adopted of the family x2*sin(t*x3); the class table's menu score")
    r = A["classes"]["table"]["BLINDb"]["b24_frenkel_lattice_shear"]; print(f"   class table: best menu formula {r['menu_formula']} agrees at {r['menu_term']:.4f} (line 0.99), class {r['class_menu']}")
    for m in S["BLINDb"]:
        g = grp("BLINDb", m, "b24_frenkel_lattice_shear")
        print(f"   {m:<7} INV adopted " + ", ".join(f"{x['at']}: {list(x['members'])[0]} (evidence {x['evidence']:.1f})" for x in S["BLINDb"][m]["arms"]["INV"]["menu_adopted"] if x["name"] == "x2*sin(t*x3)")
              + f"; outside BASE {g['BASE']['out']:.3f} SYM {g['SYM']['out']:.3f} LEARN {g['LEARN']['out']:.3f} NAME {g['NAME']['out']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])

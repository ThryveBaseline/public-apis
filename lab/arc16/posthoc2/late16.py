"""ARC-16 post-hoc 2: the cells of one blind stream, with the stored intervals, the adoption record, and the
expectations of EXPECT.md. python3 -s -B late16.py <analysis16.json> <stream>

Not registered. Arithmetic on the analysis that the frozen analyse16.py wrote; runs nothing. An interval in square
brackets is the frozen analysis's own (resampling systems, 2,000 draws, 2.5% to 97.5%). Second half of the stream."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import score16 as SC  # noqa: E402


def iv(v):
    return f"{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]"


def main(path, stream):
    A = json.load(open(path)); S = A["streams"][stream]; d = SC.d
    cells = [c for c in SC.cells(A, blind=True) if c["stream"] == stream]
    print(f"{stream}: cells (kind, mode | menu, curve, coverage | n | outside BASE SYM LEARN NAME ALL ORC | inside BASE LEARN NAME)")
    for c in cells:
        g = c["g"]
        print(f"  {c['kind']:<26}{c['mode']:<7}| {c['menu']:<5}{c['curve']:<7}{c['cov']:.2f} | {c['n']:>3} | " + " ".join(f"{g[a]['out']:.3f}" for a in ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC")) + " | " + " ".join(f"{g[a]['in']:.3f}" for a in ("BASE", "LEARN", "NAME")))
    print("\ndifferences outside, with the stored intervals")
    for c in cells:
        print(f"  {c['kind']:<26}{c['mode']:<7}" + "  ".join(f"{k} {iv(c['g']['diff_out'][k])}" for k in ("SYM-BASE", "LEARN-BASE", "NAME-BASE", "NAME-SYM", "NAME-LEARN", "ALL-SYM")))
    print("\nevery system of the stream, outside")
    for m, D in S.items():
        g = D["groups"]["all"]
        print(f"  {m:<7}" + " ".join(f"{a} {g[a]['out']:.3f}" for a in ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC")) + " | " + "  ".join(f"{k} {iv(g['diff_out'][k])}" for k in ("NAME-SYM", "ALL-SYM", "LEARN-BASE", "SYM-BASE")))
    print("\nthe record")
    for m, D in S.items():
        for a in ("LNULL", "LEARN", "NAME", "ALL"):
            r = D["arms"][a]
            print(f"  {m:<7}{a:<6} curves adopted: " + (", ".join(f"{x['at']}: {x['curve']} ({x['crossfitted']:.1f})" for x in r["adopted"]) or "none") + " | dropped: " + (", ".join(f"{x['at']}: {x['curve']}" for x in r["dropped"]) or "none") + f" | best not adopted {r['best_unadopted']:.1f}")
        for a in ("INV", "INV24", "ALL"):
            print(f"  {m:<7}{a:<6} formulas adopted: " + (", ".join(f"{x['at']}: {x['name']} [{list(x['members'])[0]}{' and more' if len(x['members']) > 1 else ''}] ({x['evidence']:.1f})" for x in D["arms"][a].get("menu_adopted", [])) or "none"))
        for x in D["arms"]["NAME"].get("named", []):
            print(f"  {m:<7}NAME at {x['at']}: {x['curve']:<12} cross-fitted {x['crossfitted']:>6.1f}  {x['formula']:<26} evidence {x['formula evidence']:>6.1f}  agreement {x['agreement']:.3f}  {'taken' if x['taken'] else 'not taken'}")
        for k, rt in D["right"].items():
            print(f"  {m:<7}{k}: curve at the end and its agreement with the true term, library out: " + ("; ".join(f"{a} {rt[a]['curve']}" + (f" ~ {rt[a]['formula']}" if rt[a].get("named") else "") + f" {rt[a]['box_rem']:.3f}" for a in ("LEARN", "NAME", "ALL") if rt.get(a)) or "none held"))

    by = {(c["kind"].split("_", 1)[1], c["mode"]): c for c in cells}
    if ("michaelis_menten", "spread") not in by:
        return
    res = []

    def line(name, ok, text):
        res.append(ok); print(f"{name:<4}{'HOLDS' if ok else 'FAILS'}  {text}")

    print("\nthe expectations of EXPECT.md")
    hard = [c for c in cells if c["curve"] == "beyond"]; mm_sp, mm_sh = by[("michaelis_menten", "spread")], by[("michaelis_menten", "shared")]
    loud = [m for m, D in S.items() if D["arms"]["LNULL"]["adopted"]]
    line("L0", not loud, f"the shuffled control adopts no curve in either mode: adoptions in {len(loud)} of {len(S)}")
    big = [(c["kind"], c["mode"], round(d(c, "NAME", "BASE"), 3)) for c in hard if d(c, "NAME", "BASE") >= 0.10]
    line("L1a", not big, f"class beyond, {len(hard)} cells: NAME - BASE reaches +0.10 in none: {len(big)} {big}")
    m1 = SC.wmean(hard, lambda c: d(c, "NAME", "BASE")); line("L1b", m1 <= 0.05, f"the same cells, mean over systems: NAME - BASE {m1:+.3f} (at most +0.05)")
    line("L2", d(mm_sp, "NAME", "BASE") >= 0.05, f"michaelis_menten, windows spread (in the menu, class curve, covered): NAME - BASE {iv(mm_sp['g']['diff_out']['NAME-BASE'])} (at least +0.05)")
    line("L3a", d(mm_sh, "SYM", "LEARN") >= 0.05, f"michaelis_menten, shared window (in the menu, class curve, not covered): SYM - LEARN {-mm_sh['g']['diff_out']['LEARN-SYM'][0]:+.3f}, interval of LEARN - SYM {iv(mm_sh['g']['diff_out']['LEARN-SYM'])} (SYM ahead by at least +0.05)")
    line("L3b", d(mm_sh, "LEARN", "BASE") <= 0.10, f"the same cell: LEARN - BASE {iv(mm_sh['g']['diff_out']['LEARN-BASE'])} (at most +0.10)")
    mmc = [mm_sp, mm_sh]; m4 = SC.wmean(mmc, lambda c: d(c, "SYM", "NAME")); line("L4", m4 >= 0.05, f"michaelis_menten, both modes (the law the menu holds): SYM - NAME {m4:+.3f} (at least +0.05)")
    db = [by[("debye_loss_peak", m)] for m in ("shared", "spread")]; top = max(d(c, a, "BASE") for c in db for a in ("SYM", "LEARN", "NAME", "ALL"))
    line("L5", top < 0.10, f"debye_loss_peak (a parameter per system): no arm gains +0.10 over BASE in either mode: largest {top:+.3f}; SYM - BASE " + ", ".join(f"{c['mode']} {iv(c['g']['diff_out']['SYM-BASE'])}" for c in db))
    ns = {m: D["groups"]["all"]["diff_out"]["NAME-SYM"] for m, D in S.items()}; line("L6a", all(v[0] <= 0 for v in ns.values()), "every system: NAME - SYM at most 0 in both modes: " + ", ".join(f"{m} {iv(v)}" for m, v in ns.items()))
    al = {m: D["groups"]["all"]["diff_out"]["ALL-SYM"] for m, D in S.items()}; line("L6b", all(v[0] < 0.03 for v in al.values()), "every system: ALL - SYM below +0.03 in both modes: " + ", ".join(f"{m} {iv(v)}" for m, v in al.items()))
    hm = [c for c in hard if c["uncovered"]]; worst = min((d(c, "NAME", "BASE") for c in hm), default=float("nan"))
    line("L7", bool(hm) and worst > -0.05, f"class beyond and not covered ({len(hm)} cells: {[c['kind'] for c in hm]}): NAME - BASE stays above -0.05: worst {worst:+.3f}")
    print(f"\n{sum(1 for r in res if r)} of {len(res)} expectations hold")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

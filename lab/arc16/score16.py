"""ARC-16 scoring against the registered expectations (PREREG.md section 5). python3 -s score16.py <analysis.json>

Reads only the analysis. Every expectation is a count or a difference defined here, with its registered bound; the line
says what was seen and HOLDS or FAILS. Hit rates are on the second half of each stream, at the tolerance of the analysis.

A **cell** is one kind that adds a term, in one stream and one window mode. Its classes come from the class table made
before the run (classes16.py): menu (`menu`, `no`, `language`), curve (`curve`, `near`, `beyond`) and coverage (a share).
covered = coverage of 0.6 or more; uncovered = 0.2 or less. `out` and `in` are hit rates outside and inside the window."""
import json
import sys

COVERED, UNCOVERED = 0.6, 0.2
LAB = ["COVER", "SINGLE", "COMPOSITE"]


def cells(A, streams=None, blind=False):
    out = []; table = A["classes"]["table"]
    for sn, modes in A["streams"].items():
        if (streams is not None and sn not in streams) or (blind != sn.startswith("BLIND")):
            continue
        rows = table.get(sn) or (table["COVER"] if sn.startswith("COVER") else {})
        for mode, D in modes.items():
            for k, r in rows.items():
                g = D["groups"].get(k)
                if g and g["n"]:
                    cov = r["coverage"].get(f"{sn}_{mode}")
                    out.append({"stream": sn, "mode": mode, "kind": k, "menu": r["class_menu"], "curve": r["class_curve"], "cov": cov, "covered": cov >= COVERED, "uncovered": cov <= UNCOVERED,
                                "param": r["parameter"], "g": g, "right": D["right"].get(k, {}), "n": g["n"]})
    return out


def d(c, a, b, where="out"):
    return c["g"][a][where] - c["g"][b][where]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def wmean(cs, f):
    """mean over systems (cells weighted by their number of systems)"""
    n = sum(c["n"] for c in cs)
    return sum(c["n"] * f(c) for c in cs) / n if n else float("nan")


def main(path):
    A = json.load(open(path)); S = A["streams"]; res = []

    def line(name, ok, text):
        res.append(ok); print(f"{name:<5}{'HOLDS' if ok else 'FAILS' if ok is not None else 'n/a  '}  {text}")

    def count(name, cs, f, need, text, show=lambda c: ""):
        got = [c for c in cs if f(c)]; miss = [f"{c['stream']} {c['mode']} {c['kind']}{show(c)}" for c in cs if not f(c)]
        line(name, (len(got) >= need(len(cs))) if cs else None, f"{text}: {len(got)} of {len(cs)} (registered: at least {need(len(cs)) if cs else '-'})" + (f"; not: {miss}" if miss else ""))

    lab = cells(A, LAB); cur = [c for c in lab if c["curve"] == "curve"]; sm = [(sn, m) for sn in S for m in S[sn]]
    # --- the control and the price
    loud = [f"{sn} {m}" for sn, m in sm if S[sn][m]["arms"].get("LNULL", {}).get("adopted")]
    line("E1", not loud, f"the shuffled control adopts no curve in any stream and mode: adoptions in {len(loud)} of {len(sm)} {loud}")
    if "NONE" in S:
        ad = sum(len(S["NONE"][m]["arms"][a]["adopted"]) for m in S["NONE"] for a in ("LEARN", "NAME")); worst = max(abs(S["NONE"][m]["groups"]["all"][a][w] - S["NONE"][m]["groups"]["all"]["BASE"][w]) for m in S["NONE"] for a in ("LEARN", "NAME", "ALL") for w in ("in", "out"))
        line("E2", ad == 0 and worst <= 0.03, f"nothing to learn (NONE): {ad} curves adopted by LEARN and NAME; largest difference from BASE over LEARN, NAME, ALL, inside and outside, both modes {worst:.3f} (registered: none adopted, at most 0.03)")
    # --- learning
    count("E3", cur, lambda c: c["right"].get("LEARN", {}).get("data_rem", 0) >= 0.9, lambda n: round(0.75 * n), "LEARN holds a curve that agrees with the true term where the data are (0.9, library out), cells of class curve in COVER, SINGLE, COMPOSITE",
          lambda c: f" {c['right'].get('LEARN', {}).get('data_rem', 0):.2f}")
    count("E4", cur, lambda c: d(c, "LEARN", "BASE", "in") >= 0.10, lambda n: round(0.75 * n), "LEARN - BASE inside the window at least +0.10, the same cells", lambda c: f" {d(c, 'LEARN', 'BASE', 'in'):+.2f}")
    # --- coverage
    sh = [c for c in cur if c["mode"] == "shared"]; cov = [c for c in sh if c["covered"]]; unc = [c for c in sh if c["uncovered"]]
    count("E5a", cov, lambda c: d(c, "LEARN", "BASE") >= 0.15, lambda n: round(0.7 * n), "shared window, argument covered: LEARN - BASE outside at least +0.15", lambda c: f" {d(c, 'LEARN', 'BASE'):+.2f}")
    gu = wmean(unc, lambda c: d(c, "LEARN", "BASE")); gc = wmean(cov, lambda c: d(c, "LEARN", "BASE")); gap = gc - gu
    line("E5b", (gu <= 0.15) if unc else None, f"shared window, argument not covered ({len(unc)} cells): LEARN - BASE outside, mean over systems {gu:+.3f} (registered: at most +0.15); by cell {[round(d(c, 'LEARN', 'BASE'), 2) for c in unc]}")
    line("E5c", (gap >= 0.20) if cov and unc else None, f"shared window: mean gain outside, covered minus not covered, {gap:+.3f} (covered {gc:+.3f}, not covered {gu:+.3f}; registered: at least +0.20)")
    sp = [c for c in cur if c["mode"] == "spread"]
    count("E5d", sp, lambda c: d(c, "LEARN", "BASE") >= 0.08, lambda n: round(0.7 * n), "windows spread (every argument mostly covered): LEARN - BASE outside at least +0.08", lambda c: f" {d(c, 'LEARN', 'BASE'):+.2f}")
    # --- naming
    nm = [c for c in unc if c["menu"] == "menu"]
    count("E6a", nm, lambda c: c["right"].get("NAME", {}).get("named", False), lambda n: (n + 1) // 2, "shared window, not covered, law in the menu: the curve is named at the end of the stream")
    gn = [d(c, "NAME", "LEARN") for c in nm]
    line("E6b", (wmean(nm, lambda c: d(c, "NAME", "LEARN")) >= 0.05 and max(gn) >= 0.15) if nm else None, f"the same cells: NAME - LEARN outside, mean over systems {wmean(nm, lambda c: d(c, 'NAME', 'LEARN')):+.3f}, best cell {max(gn, default=float('nan')):+.3f} (registered: mean at least +0.05 and best cell at least +0.15); by cell {[(c['kind'], round(x, 2)) for c, x in zip(nm, gn)]}")
    no = [c for c in cells(A, LAB + ["BEYOND"]) if c["menu"] == "no"]; worst = min([d(c, "NAME", "LEARN") for c in no], default=float("nan")); pooled = wmean(no, lambda c: d(c, "NAME", "LEARN"))
    line("E6c", (pooled >= -0.02 and worst >= -0.10) if no else None, f"law not in the menu ({len(no)} cells): NAME - LEARN outside, mean over systems {pooled:+.3f}, worst cell {worst:+.3f} (registered: mean at least -0.02, no cell below -0.10)")
    # --- two ways to grow
    a = [c for c in cur if c["menu"] == "no" and c["covered"]]
    count("E7a", a, lambda c: d(c, "LEARN", "SYM") >= 0.05, lambda n: round(0.6 * n), "law not in the menu, argument covered (both modes): LEARN - SYM outside at least +0.05", lambda c: f" {d(c, 'LEARN', 'SYM'):+.2f}")
    line("E7b", (wmean(a, lambda c: d(c, "LEARN", "SYM")) >= 0.15) if a else None, f"the same cells, mean over systems: LEARN - SYM outside {wmean(a, lambda c: d(c, 'LEARN', 'SYM')):+.3f} (registered: at least +0.15)")
    line("E7c", (wmean(nm, lambda c: d(c, "SYM", "LEARN")) >= 0.10) if nm else None, f"law in the menu, argument not covered (shared, {len(nm)} cells): SYM - LEARN outside, mean over systems {wmean(nm, lambda c: d(c, 'SYM', 'LEARN')):+.3f} (registered: at least +0.10); by cell {[(c['kind'], round(d(c, 'SYM', 'LEARN'), 2)) for c in nm]}")
    line("E7d", (wmean(nm, lambda c: d(c, "NAME", "SYM")) <= 0.0) if nm else None, f"the same cells: NAME - SYM outside, mean over systems {wmean(nm, lambda c: d(c, 'NAME', 'SYM')):+.3f} (registered: at most 0, the menu keeps its lead); by cell {[(c['kind'], round(d(c, 'NAME', 'SYM'), 2)) for c in nm]}")
    tm = [(sn, m) for sn, m in sm if sn in LAB + ["BEYOND", "COVERlo", "COVERhi"]]; short = [(sn, m, round(S[sn][m]["groups"]["all"]["ALL"]["out"] - max(S[sn][m]["groups"]["all"][x]["out"] for x in ("INV", "INV24", "NAME")), 3)) for sn, m in tm]
    bad = [s for s in short if s[2] < -0.03]
    line("E8", len(bad) <= 3, f"both ways together: ALL against the best of INV, INV24 and NAME, every system, outside; short by more than 0.03 in {len(bad)} of {len(short)} lab streams and modes {bad} (registered: at most 3); mean {mean(s[2] for s in short):+.3f}; all {short}")
    # --- beyond
    by = [c for c in cells(A, ["BEYOND"]) if c["curve"] == "beyond"]
    line("E9", (wmean(by, lambda c: d(c, "LEARN", "BASE")) <= 0.12) if by else None, f"laws no curve holds (BEYOND, class beyond, {len(by)} cells): LEARN - BASE outside, mean over systems {wmean(by, lambda c: d(c, 'LEARN', 'BASE')):+.3f} (registered: at most +0.12); inside {wmean(by, lambda c: d(c, 'LEARN', 'BASE', 'in')):+.3f}")
    # --- the price on systems with nothing to learn
    pr = [(sn, m, round(S[sn][m]["groups"]["language"]["LEARN"]["out"] - S[sn][m]["groups"]["language"]["BASE"]["out"], 3)) for sn, m in sm if sn in LAB + ["BEYOND"] and S[sn][m]["groups"]["language"]["n"]]
    line("E13", (mean(x[2] for x in pr) >= -0.04 and min(x[2] for x in pr) >= -0.12) if pr else None, f"kinds with no missing term, in the streams that have laws: LEARN - BASE outside, mean of {len(pr)} streams and modes {mean(x[2] for x in pr):+.3f}, worst {min(pr, key=lambda x: x[2]) if pr else '-'} (registered: mean at least -0.04, none below -0.12)")
    # --- noise
    if "COVERlo" in S and "COVERhi" in S:
        g = {sn: mean(S[sn][m]["groups"]["missing"]["LEARN"]["out"] - S[sn][m]["groups"]["missing"]["BASE"]["out"] for m in S[sn]) for sn in ("COVERlo", "COVER", "COVERhi")}
        line("E10", g["COVERlo"] >= 0.40 and g["COVERhi"] >= 0.03, f"noise: LEARN - BASE outside on the kinds with a term, mean of the two modes: {g['COVERlo']:+.3f} at 0.03, {g['COVER']:+.3f} at 0.1, {g['COVERhi']:+.3f} at 0.3 (registered: at least +0.40 at 0.03 and +0.03 at 0.3)")
    # --- other people's laws
    bl = cells(A, blind=True)
    if bl:
        yes = [c for c in bl if c["curve"] == "curve" and c["covered"]]; nob = [c for c in bl if c["curve"] == "beyond"]; f = lambda c: d(c, "NAME", "BASE")  # noqa: E731
        line("E11a", wmean(yes, f) >= 0.10 if yes else None, f"blind quantities, class curve and covered ({len(yes)} cells): NAME - BASE outside, mean over systems {wmean(yes, f):+.3f} (registered: at least +0.10)")
        line("E11b", wmean(nob, f) <= 0.10 if nob else None, f"blind quantities, class beyond ({len(nob)} cells): NAME - BASE outside, mean over systems {wmean(nob, f):+.3f} (registered: at most +0.10)")
        line("E11c", (wmean(yes, f) - wmean(nob, f) >= 0.05) if yes and nob else None, f"blind quantities: the difference of the two {wmean(yes, f) - wmean(nob, f):+.3f} (registered: at least +0.05)")
        bs = [(sn, m) for sn, m in sm if sn.startswith("BLIND")]; n = lambda sn, m: S[sn][m]["groups"]["all"]["n"]; tot = sum(n(*x) for x in bs)  # noqa: E731
        pooled = {p: sum(n(sn, m) * S[sn][m]["groups"]["all"]["diff_out"][p][0] for sn, m in bs) / tot for p in ("ALL-SYM", "NAME-SYM", "LEARN-BASE", "NAME-BASE", "SYM-BASE", "ALL-BASE")}
        line("E12a", pooled["ALL-SYM"] >= 0.03, f"blind streams, every system, outside: ALL - SYM {pooled['ALL-SYM']:+.3f} (registered: at least +0.03); ALL - BASE {pooled['ALL-BASE']:+.3f}, SYM - BASE {pooled['SYM-BASE']:+.3f}, NAME - BASE {pooled['NAME-BASE']:+.3f}, LEARN - BASE {pooled['LEARN-BASE']:+.3f}")
        nomenu = [c for c in bl if c["menu"] == "no" and c["curve"] == "curve" and c["covered"]]
        line("E12b", (wmean(nomenu, lambda c: d(c, "NAME", "SYM")) >= 0.10) if nomenu else None, f"blind quantities not in the menu, class curve and covered ({len(nomenu)} cells): NAME - SYM outside {wmean(nomenu, lambda c: d(c, 'NAME', 'SYM')):+.3f} (registered: at least +0.10)")
        inmenu = [c for c in bl if c["menu"] == "menu"]
        line("E12c", (wmean(inmenu, lambda c: d(c, "SYM", "NAME")) >= 0.05) if inmenu else None, f"blind quantities in the menu ({len(inmenu)} cells): SYM - NAME outside {wmean(inmenu, lambda c: d(c, 'SYM', 'NAME')):+.3f} (registered: at least +0.05, the menu keeps its lead on laws it holds)")
    held = sum(1 for r in res if r); scored = sum(1 for r in res if r is not None)
    print(f"\n{held} of {scored} expectations hold")
    # --- the table of cells
    print("\ncells: stream, mode, kind | menu, curve, coverage | outside: BASE SYM LEARN NAME ALL ORC | inside: BASE LEARN | curve held by NAME and its agreement with the truth (library out)")
    for c in cells(A, LAB + ["BEYOND", "COVERlo", "COVERhi"]) + cells(A, blind=True):
        g = c["g"]; r = c["right"].get("NAME") or {}
        print(f"  {c['stream']:<10}{c['mode']:<7}{c['kind'][:28]:<29}| {c['menu']:<8} {c['curve']:<6} {c['cov']:.2f} | " + " ".join(f"{g[a]['out']:.3f}" if a in g else "  -  " for a in ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC"))
              + f" | {g['BASE']['in']:.3f} {g['LEARN']['in']:.3f} | " + (f"{r['curve']}" + (f" ~ {r['formula']}" if r.get("named") else "") + f" {r['box_rem']:.2f}" + (f"; LEARN where the data are {c['right']['LEARN']['data_rem']:.2f}" if c["right"].get("LEARN") else "") if r else "-"))


if __name__ == "__main__":
    main(sys.argv[1])

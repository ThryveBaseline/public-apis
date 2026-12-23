"""ARC-16, after the outcome: arithmetic on the stored analysis. python3 -s -B after16.py <analysis16.json>

Not registered. Written after the registered run's score had been read, to compute figures the results text quotes and
the registered scripts do not print. It runs nothing: every number is a sum or a difference of numbers in the analysis.
Because it was written with the outcome in view, nothing here is a test.

  A  what naming costs or gains, by the kind of cell (the registration had an expectation for two of the three kinds)
  B  both ways together against the better single way, on the blind streams
  C  when the right curve was adopted: a curve adopted after system 300 cannot help the half that is scored
  D  the side forecast on the outside author's four quantities (side/EXPECT.md)
  E  the cells of E12b one by one
  F  how many curves were adopted, and the weakest"""
import json
import sys

import score16 as SC

RIGHT = 0.9  # a held curve agrees with the true term where the data are (E3's bound)


def main(path):
    A = json.load(open(path)); S = A["streams"]; cohort = {s["name"]: s.get("cohort") for s in A["meta"]["streams"]}
    lab = SC.cells(A, ["COVER", "SINGLE", "COMPOSITE", "BEYOND", "COVERlo", "COVERhi"]); bl = SC.cells(A, blind=True)
    f = lambda a, b: (lambda c: SC.d(c, a, b))  # noqa: E731

    print("A  NAME - LEARN outside, mean over systems (cells): what naming changes")
    for label, cs in (("lab", lab), ("blind", bl)):
        for nm, pick in (("law in the menu, argument covered     (no registered expectation)", lambda c: c["menu"] == "menu" and c["covered"]),
                         ("law in the menu, argument not covered (E6b, lab cells of SINGLE and COMPOSITE)", lambda c: c["menu"] == "menu" and c["uncovered"]),
                         ("law not in the menu                   (E6c on the lab's cells)", lambda c: c["menu"] == "no")):
            sel = [c for c in cs if pick(c)]
            if sel:
                worst = min(sel, key=f("NAME", "LEARN")); best = max(sel, key=f("NAME", "LEARN"))
                print(f"   {label:<6}{nm:<80} {len(sel):>3} cells {SC.wmean(sel, f('NAME', 'LEARN')):+.3f}; worst {worst['stream']} {worst['mode']} {worst['kind']} {f('NAME', 'LEARN')(worst):+.3f}; best {best['stream']} {best['mode']} {best['kind']} {f('NAME', 'LEARN')(best):+.3f}")
    sel = [c for c in lab if c["menu"] == "menu" and c["covered"]]
    print("   the lab's cells with the law in the menu and the argument covered, one by one (LEARN, NAME, difference; the name held at the end and its agreement):")
    for c in sel:
        r = c["right"].get("NAME", {})
        print(f"     {c['stream']:<10}{c['mode']:<7}{c['kind']:<16}{c['g']['LEARN']['out']:.3f} {c['g']['NAME']['out']:.3f} {f('NAME', 'LEARN')(c):+.3f}   {r.get('formula') or 'not named'} {r.get('box_rem', float('nan')):.2f}")
    for sn in ("COVERlo", "COVER", "COVERhi"):
        for m in S.get(sn, {}):
            L, N = S[sn][m]["arms"]["LEARN"], S[sn][m]["arms"]["NAME"]
            print(f"   {sn} {m}: LEARN adopted {[(a['at'], a['curve']) for a in L['adopted']]} dropped {len(L['dropped'])}; NAME adopted {[(a['at'], a['curve']) for a in N['adopted']]} dropped {len(N['dropped'])}")

    print("\nB  blind streams, every system, outside: ALL against each single way and against the better of SYM and NAME")
    tot = {"SYM": 0.0, "NAME": 0.0, "LEARN": 0.0, "best": 0.0}; nsm = 0; ahead = {"SYM": 0, "NAME": 0}
    for sn in S:
        if not sn.startswith("BLIND"):
            continue
        for m in S[sn]:
            g = S[sn][m]["groups"]["all"]; o = {a: g[a]["out"] for a in ("BASE", "SYM", "LEARN", "NAME", "ALL")}; best = max(o["SYM"], o["NAME"]); nsm += 1
            for k in ("SYM", "NAME", "LEARN"):
                tot[k] += o["ALL"] - o[k]
            tot["best"] += o["ALL"] - best; ahead["SYM" if o["SYM"] > o["NAME"] else "NAME"] += 1
            print(f"   {sn} {m:<7} BASE {o['BASE']:.3f} SYM {o['SYM']:.3f} LEARN {o['LEARN']:.3f} NAME {o['NAME']:.3f} ALL {o['ALL']:.3f} | ALL - SYM {o['ALL'] - o['SYM']:+.3f}  ALL - NAME {o['ALL'] - o['NAME']:+.3f}  ALL - better {o['ALL'] - best:+.3f}  ({cohort.get(sn)})")
    nsm = max(nsm, 1)
    print(f"   mean of {nsm}: ALL - SYM {tot['SYM'] / nsm:+.3f}; ALL - NAME {tot['NAME'] / nsm:+.3f}; ALL - LEARN {tot['LEARN'] / nsm:+.3f}; ALL - the better of SYM and NAME {tot['best'] / nsm:+.3f}; SYM ahead of NAME in {ahead['SYM']}, NAME ahead in {ahead['NAME']}")

    print("\nC  cells of class curve with the argument covered: was the right curve held at the end (LEARN, agreement where the data are at least 0.9), and when was it adopted?")
    for label, cs in (("lab (COVER, SINGLE, COMPOSITE)", [c for c in lab if c["stream"] in SC.LAB]), ("blind", bl)):
        sel = [c for c in cs if c["curve"] == "curve" and c["covered"]]; rows = {"right curve, adopted by system 300": [], "right curve, adopted after 300": [], "no right curve at the end": []}
        for c in sel:
            r = c["right"].get("LEARN", {}); arm = S[c["stream"]][c["mode"]]["arms"]["LEARN"]; at = {a["curve"]: a["at"] for a in arm["adopted"]}.get(r.get("curve"))
            ok = r.get("data_rem", 0.0) >= RIGHT and at is not None
            rows["no right curve at the end" if not ok else "right curve, adopted by system 300" if at <= 300 else "right curve, adopted after 300"].append((c, at, r))
        print(f"   {label}: {len(sel)} cells")
        for nm, rs in rows.items():
            cc = [c for c, _, _ in rs]
            print(f"     {nm:<36}{len(rs):>3} cells  LEARN - BASE outside {SC.wmean(cc, f('LEARN', 'BASE')):+.3f}  SYM - BASE {SC.wmean(cc, f('SYM', 'BASE')):+.3f}  ORC - BASE {SC.wmean(cc, f('ORC', 'BASE')):+.3f}")
            for c, at, r in rs:
                print(f"        {c['stream']:<10}{c['mode']:<7}{c['kind']:<30} at {at if at is not None else '-':>4}  agreement {r.get('data_rem', float('nan')):.2f}  LEARN - BASE {f('LEARN', 'BASE')(c):+.3f}  ({r.get('curve', 'no curve')})")

    print("\nD  the side forecast (side/EXPECT.md): NAME - BASE outside at least +0.10 on the outside author's quantities")
    fore = {("spread", "b71_rectified_carrier")}; right = 0; n = 0
    for c in bl:
        if cohort.get(c["stream"]) == "outside":
            v = f("NAME", "BASE")(c); said = (c["mode"], c["kind"]) in fore; n += 1; right += said == (v >= 0.10)
            print(f"   {c['mode']:<7}{c['kind']:<26}{v:+.3f}  forecast {'yes' if said else 'no '}  outcome {'yes' if v >= 0.10 else 'no '}  {'right' if said == (v >= 0.10) else 'WRONG'}")
    print(f"   {right} of {n} answers right (the lab's forecast; the outside author gave the same list for windows spread and none for the shared window)")

    print("\nE  the cells of E12b (blind, not in the menu, class curve, covered): NAME - SYM outside")
    sel = [c for c in bl if c["menu"] == "no" and c["curve"] == "curve" and c["covered"]]
    for c in sorted(sel, key=f("NAME", "SYM")):
        print(f"   {c['stream']:<8}{c['mode']:<7}{c['kind']:<30}{c['n']:>3} systems  SYM {c['g']['SYM']['out']:.3f}  NAME {c['g']['NAME']['out']:.3f}  {f('NAME', 'SYM')(c):+.3f}  ({cohort.get(c['stream'])})")
    for m in ("shared", "spread"):
        cm = [c for c in sel if c["mode"] == m]; cl = [c for c in cm if cohort.get(c["stream"]) == "lab"]
        print(f"   {m}: {len(cm)} cells {SC.wmean(cm, f('NAME', 'SYM')):+.3f}; the lab cohort's {len(cl)} cells {SC.wmean(cl, f('NAME', 'SYM')):+.3f}")
    print(f"   NAME ahead in {sum(f('NAME', 'SYM')(c) > 0 for c in sel)} of {len(sel)}; every cell {SC.wmean(sel, f('NAME', 'SYM')):+.3f}; without the outside cohort's cell {SC.wmean([c for c in sel if cohort.get(c['stream']) == 'lab'], f('NAME', 'SYM')):+.3f}")

    print("\nF  curves adopted (cross-fitted evidence; threshold 14.696)")
    for arm in ("LEARN", "NAME", "ALL", "LNULL"):
        ad = [(a["crossfitted"], sn, m, a["curve"], a["at"]) for sn in S for m in S[sn] for a in S[sn][m]["arms"][arm]["adopted"]]; se = sum(S[sn][m]["arms"][arm]["searches"] for sn in S for m in S[sn])
        late = sum(a[4] > 300 for a in ad)
        print(f"   {arm:<6}{len(ad):>4} adopted in {se} searches over {sum(len(S[sn]) for sn in S)} streams and modes" + (f"; weakest {min(ad)[0]:.1f} ({min(ad)[1]} {min(ad)[2]} {min(ad)[3]}); {late} after system 300" if ad else "")
              + f"; best not adopted {max(S[sn][m]['arms'][arm]['best_unadopted'] for sn in S for m in S[sn]):.1f}")
    for grp, pick in (("lab streams", lambda sn: not sn.startswith("BLIND")), ("blind streams", lambda sn: sn.startswith("BLIND"))):
        ats = [a["at"] for sn in S if pick(sn) for m in S[sn] for a in S[sn][m]["arms"]["LEARN"]["adopted"]]
        print(f"   LEARN, {grp}: adopted at " + ", ".join(f"{t}: {ats.count(t)}" for t in sorted(set(ats))) + f"; {sum(t <= 300 for t in ats)} of {len(ats)} by system 300")


if __name__ == "__main__":
    main(sys.argv[1])

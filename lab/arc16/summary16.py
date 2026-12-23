"""ARC-16: descriptive summaries of the registered analysis. python3 -s summary16.py <analysis16.json>

Not registered, and not in the freeze file: written after the freeze and committed before the registered run had
finished, with no registered outcome read. The last block (blind expectations by cohort) was added with
correction 1 (CORRECTIONS.md), also before any outcome was read. It computes nothing new from the predictions. It re-aggregates numbers
that analysis16.json already holds, so that the tables quoted in RESULTS.md come from code and not from arithmetic
by hand. Hit rates are on the second half of each stream, as in score16.py."""
import json
import sys

import score16 as SC

ARMS = ("BASE", "SYM", "LEARN", "NAME", "ALL", "LNULL", "GIVEN", "ORC")


def main(path):
    A = json.load(open(path)); S = A["streams"]; sm = [(sn, m) for sn in S for m in S[sn]]
    for grp, title in (("all", "every system"), ("missing", "kinds that add a term"), ("language", "kinds with no missing term")):
        for where in ("out", "in"):
            print(f"\n{title}, hit rate {'outside' if where == 'out' else 'inside'} the window: " + " ".join(f"{a:>6}" for a in ARMS) + "   SYM is")
            for sn, m in sm:
                g = S[sn][m]["groups"].get(grp)
                if g and g["n"]:
                    print(f"  {sn:<10}{m:<7}{g['n']:>4} " + " ".join(f"{g[a][where]:6.3f}" if a in g else "     -" for a in ARMS) + f"   {S[sn][m]['sym']}")
    print("\nwhat was adopted (system count at adoption; evidence; for a learned curve its cross-fitted evidence and its twin's)")
    for sn, m in sm:
        R = S[sn][m]["arms"]; print(f"  {sn} {m}")
        for a in ("INV", "INV24", "ALL"):
            print(f"    {a:<6}menu: " + ("; ".join(f"{t['at']} {t['name']} {t['evidence']}" + (" " + ",".join(t["members"]) if len(t.get("members", {})) == 1 else f" ({len(t.get('members', {}))} members)") for t in R[a]["menu_adopted"]) or "nothing"))
        for a in ("LEARN", "NAME", "ALL", "LNULL"):
            r = R[a]; print(f"    {a:<6}curves: " + ("; ".join(f"{t['at']} {t['curve']} {t['crossfitted']} twin {t['twin']}" for t in r["adopted"]) or "nothing") + (f" | dropped: {len(r['dropped'])}" if r["dropped"] else "") + f" | best not adopted {r['best_unadopted']}")
            if r["named"]:
                print("          named: " + "; ".join(f"{t['at']} {t['curve']} ~ {t['formula']} (evidence {t['formula evidence']}, agreement {t['agreement']})" for t in r["named"]))
    thr = {round(float(S[sn][m]["arms"]["INV"]["threshold"]), 3) for sn, m in sm}; ctl = [float(S[sn][m]["arms"]["LNULL"]["best_unadopted"]) for sn, m in sm]
    print(f"\nthreshold(s) {sorted(thr)}; the shuffled control's best evidence over {len(ctl)} streams and modes: largest {max(ctl):.1f}, median {sorted(ctl)[len(ctl) // 2]:.1f}")
    print("\nseconds per stream and mode (wall clock of each part, 4 parts at once): min, mean, max, total")
    tot = 0.0
    for a in A["meta"]["arms"]:
        v = [S[sn][m]["sec"][a] for sn, m in sm if a in S[sn][m]["sec"]]; tot += sum(v)
        if v:
            print(f"  {a:<6}{min(v):8.0f}{sum(v) / len(v):8.0f}{max(v):8.0f}{sum(v):9.0f}")
    print(f"  all arms: {tot:.0f} s over {len(sm)} streams and modes, {tot / len(sm):.0f} s each")
    bl = SC.cells(A, blind=True)
    if bl:
        print("\nblind cells by class (menu, curve, covered): cells, quantities | outside, mean over systems: BASE SYM LEARN NAME ALL ORC")
        for me in ("menu", "no", "language"):
            for cu in ("curve", "near", "beyond"):
                for cov, lab in ((True, "covered"), (False, "not covered")):
                    cs = [c for c in bl if c["menu"] == me and c["curve"] == cu and c["covered"] == cov]
                    if cs:
                        print(f"  {me:<9}{cu:<7}{lab:<12}{len(cs):>3}{len({c['kind'] for c in cs}):>3} | " + " ".join(f"{SC.wmean(cs, lambda c: c['g'][a]['out']):.3f}" for a in ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC")))
        print("\nblind cells by mode and curve class: cells | outside, mean over systems: BASE SYM LEARN NAME ALL ORC")
        for m in ("shared", "spread"):
            for cu in ("curve", "near", "beyond"):
                cs = [c for c in bl if c["mode"] == m and c["curve"] == cu]
                if cs:
                    print(f"  {m:<8}{cu:<7}{len(cs):>3} | " + " ".join(f"{SC.wmean(cs, lambda c: c['g'][a]['out']):.3f}" for a in ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC")))


def lab_only(A):
    """the registered blind quantities of score16.py, recomputed on the lab cohort alone (added with correction 1, before any outcome was read)"""
    S = A["streams"]; cohort = {s["name"]: s.get("cohort") for s in A["meta"]["streams"]}
    print("\nblind expectations by cohort (the registered verdicts are score16.py's, on every cohort together): cells and value")
    for label, keep in (("every cohort", lambda sn: True), ("lab cohort alone", lambda sn: cohort.get(sn) == "lab"), ("outside cohort alone", lambda sn: cohort.get(sn) == "outside")):
        bl = [c for c in SC.cells(A, blind=True) if keep(c["stream"])]
        if not bl:
            continue
        f = lambda c: SC.d(c, "NAME", "BASE")  # noqa: E731
        yes = [c for c in bl if c["curve"] == "curve" and c["covered"]]; nob = [c for c in bl if c["curve"] == "beyond"]
        bs = [(sn, m) for sn in S if sn.startswith("BLIND") and keep(sn) for m in S[sn]]; tot = sum(S[sn][m]["groups"]["all"]["n"] for sn, m in bs)
        e12a = sum(S[sn][m]["groups"]["all"]["n"] * S[sn][m]["groups"]["all"]["diff_out"]["ALL-SYM"][0] for sn, m in bs) / tot
        nomenu = [c for c in yes if c["menu"] == "no"]; inmenu = [c for c in bl if c["menu"] == "menu"]
        print(f"  {label:<21} E11a {len(yes):>2} {SC.wmean(yes, f):+.3f} | E11b {len(nob):>2} {SC.wmean(nob, f):+.3f} | E11c {SC.wmean(yes, f) - SC.wmean(nob, f):+.3f} | E12a {len(bs):>2} {e12a:+.3f} | "
              f"E12b {len(nomenu):>2} {SC.wmean(nomenu, lambda c: SC.d(c, 'NAME', 'SYM')):+.3f} | E12c {len(inmenu):>2} {SC.wmean(inmenu, lambda c: SC.d(c, 'SYM', 'NAME')):+.3f}")


if __name__ == "__main__":
    main(sys.argv[1]); lab_only(json.load(open(sys.argv[1])))

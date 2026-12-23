"""ARC-16: which blind quantities repeat a form the tool was developed on?

  python3 -s recur16.py table <blind folder> <the previous experiment's blind folder> <recur.json>
  python3 -s recur16.py report <analysis.json> <recur.json>

The tool of this experiment was developed on the previous experiment's material, its blind quantities included, and
most authors of both rounds are instances of one kind given one brief. A form that returns is therefore not new to
the lab, whoever wrote it. `table` measures that from the formulas alone, before any run: for every blind quantity of
this experiment, the best squared correlation on the box, with the library taken out of both, between it and any
quantity of the previous blind set, under every reordering of the three inputs and every value tried of the old
quantity's parameter. The new quantity is taken at the middle value of its own parameter (`mid`), and for a
parameter that differs from system to system also at the worst of seven values (`worst`). A quantity **recurs** at
0.98 or more at the middle value. Reads no response and no prediction.

`report` is run after the registered run. It splits the blind cells by that flag and by cohort. Nothing it prints is
a registered expectation."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc15")); sys.path.insert(0, HERE)
RECURS = 0.98


def table(new, old, outp):
    import build15 as B
    import tool15 as T
    members = []
    for nm, fn, dial in B.load_blind(old):
        for a in B.blind_dials(dial):
            for perm in itertools.permutations(range(3)):
                g = (lambda fn, a, perm: lambda x: fn(x[..., perm[0]], x[..., perm[1]], x[..., perm[2]], a) + 0.0 * x[..., 0])(fn, a, perm)
                with np.errstate(all="ignore"):
                    v = g(T.REF)
                if np.all(np.isfinite(v)) and v.std() > 1e-9:
                    members.append((f"{nm} with inputs (" + ",".join(f"x{p + 1}" for p in perm) + f") at {a:g}", g))
    out = {}
    for nm, fn, dial in B.load_blind(new):
        ds = B.blind_dials(dial); rs = [T.rightness([{"members": members}], B.blind_raw(fn, a)) for a in ds]; mid = rs[len(ds) // 2]
        out[nm] = {"mid": round(mid[0], 4), "worst": round(min(r[0] for r in rs), 4), "match": mid[2], "recurs": bool(mid[0] >= RECURS)}
        print(f"{nm:<34}{'recurs' if out[nm]['recurs'] else 'new':<7} mid {mid[0]:.3f} worst {out[nm]['worst']:.3f}  nearest: {mid[2]}")
    print(f"{sum(v['recurs'] for v in out.values())} of {len(out)} recur (0.98 or more at the middle value); compared with {len(members)} reordered old quantities")
    json.dump({"threshold": RECURS, "compared": len(members), "table": out}, open(outp, "w"), indent=1, sort_keys=True); open(outp, "a").write("\n")


def report(apath, rpath):
    import score16 as SC
    A = json.load(open(apath)); R = json.load(open(rpath))["table"]; S = A["streams"]; bl = SC.cells(A, blind=True)
    cohort = {s["name"]: s.get("cohort") for s in A["meta"]["streams"]}
    arms = ("BASE", "SYM", "LEARN", "NAME", "ALL", "ORC")
    print("by cohort, every system of its streams, hit rate outside (mean over systems): " + " ".join(arms))
    for co in sorted({c for c in cohort.values() if c}):
        sm = [(sn, m) for sn in S if cohort.get(sn) == co for m in S[sn]]; n = sum(S[sn][m]["groups"]["all"]["n"] for sn, m in sm)
        print(f"  {co:<9}{len(sm):>3} stream-modes  " + " ".join(f"{sum(S[sn][m]['groups']['all']['n'] * S[sn][m]['groups']['all'][a]['out'] for sn, m in sm) / n:.3f}" for a in arms))
    f = lambda cs, a, b: SC.wmean(cs, lambda c: SC.d(c, a, b))  # noqa: E731
    print("\nby recurrence (cells; quantities): NAME-BASE, SYM-BASE, NAME-SYM, ALL-SYM outside, mean over systems")
    for label, sel in (("every blind cell", lambda c: True), ("class curve and covered", lambda c: c["curve"] == "curve" and c["covered"]), ("class beyond", lambda c: c["curve"] == "beyond")):
        for flag in (True, False):
            cs = [c for c in bl if sel(c) and R[c["kind"]]["recurs"] == flag]
            if cs:
                print(f"  {label:<24}{'recurs' if flag else 'new':<7}{len(cs):>3} cells {len({c['kind'] for c in cs}):>3} quantities  " + " ".join(f"{f(cs, a, b):+.3f}" for a, b in (("NAME", "BASE"), ("SYM", "BASE"), ("NAME", "SYM"), ("ALL", "SYM"))))
            else:
                print(f"  {label:<24}{'recurs' if flag else 'new':<7}  0 cells")
    print("\nquantity, cohort, recurrence at the middle value, classes | NAME-BASE outside: shared, spread")
    for k in sorted({c["kind"] for c in bl}):
        cs = {c["mode"]: c for c in bl if c["kind"] == k}; c0 = next(iter(cs.values()))
        print(f"  {k:<34}{str(cohort.get(c0['stream'])):<9}{R[k]['mid']:.3f} {'recurs' if R[k]['recurs'] else 'new':<7}{c0['menu']:<5}{c0['curve']:<7}| " + " ".join(f"{SC.d(cs[m], 'NAME', 'BASE'):+.3f}" if m in cs else "   -  " for m in ("shared", "spread")))


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        report(sys.argv[2], sys.argv[3])

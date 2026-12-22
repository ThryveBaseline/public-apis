"""ARC-12 tables and verdicts. python3 -s score12.py <analysis.json> [reach.json]

Prints the tables of analyse12.py's output and the verdict on each registered expectation (PREREG.md section 5).
Means are over the three model seeds unless "every seed" is stated."""
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1])); K = sorted(R["seeds"]); S0 = R["seeds"][K[0]]; sets = list(R["meta"]["sets"])
m = lambda f: float(np.mean([f(R["seeds"][k]) for k in K]))
SY = ("G", "G12", "P", "TOOL", "GP_RESET", "G12P")
print("excess log loss over the oracle / accuracy at positions 3..23, mean of 3 seeds")
print(f"{'set':<12}" + "".join(f"{s:>16}" for s in SY) + f"{'oracle acc':>12}")
for sn in sets:
    print(f"{sn:<12}" + "".join(f"{m(lambda r: r[sn][s]['excess']):>9.3f} {m(lambda r: r[sn][s]['acc']):>6.3f}" for s in SY) + f"{m(lambda r: r[sn]['ORC']['acc']):>12.3f}")
print("combined4 (ID, NOVEL, OUT, FAR):", {n: [round(R["seeds"][k][f"combined4/{n}"], 4) for k in K] for n in ("GP_RESET", "G12P", "G", "G12")})
print("by kind")
for sn in sets:
    for kn in S0[sn]["G"]["by_kind"]:
        if kn in ("static", "haw") or sn in ("ID", "NOVEL", "OUT"): continue
        print(f"{sn+'/'+kn:<12}" + "".join(f"{m(lambda r: r[sn][s]['by_kind'][kn][0]):>9.3f} {m(lambda r: r[sn][s]['by_kind'][kn][1]):>6.3f}" for s in SY) + f"{m(lambda r: r[sn]['ORC']['by_kind'][kn]):>12.3f}"
              + f"   max rung {S0[sn]['max_rung_by_kind'][kn]}")
print("by ladder state: share, excess / accuracy over all positions, oracle accuracy, weight on G12")
for sn in sets:
    for s in S0[sn]["G"]["by_state"]:
        if sn in ("ID", "NOVEL"): continue
        print(f"{sn+'/'+s:<12}{S0[sn]['state_share'][int(s)]:>6.3f}" + "".join(f"{m(lambda r: r[sn][y]['by_state'][s][0]):>9.3f} {m(lambda r: r[sn][y]['by_state'][s][1]):>6.3f}" for y in SY)
              + f"{m(lambda r: r[sn]['ORC']['by_state'][s]):>9.3f}{m(lambda r: r[sn]['weight_on_G12_by_state'][s]):>8.3f}")
print("identity where no second growth:", {sn: S0[sn]["identical_where_no_second_growth"] for sn in sets}, "share with a second growth:", {sn: round(S0[sn]["share_sequences_second_growth"], 3) for sn in sets})
SB = ("FLAT", "TOOL", "GF", "G12", "GFP", "G12P", "GP_RESET")
print(f"\nfirst {R['meta']['NF']} sequences: flat space against ladder"); print(f"{'set':<12}" + "".join(f"{s:>16}" for s in SB))
for sn in sets:
    print(f"{sn:<12}" + "".join(f"{m(lambda r: r[sn]['sub'][s]['excess']):>9.3f} {m(lambda r: r[sn]['sub'][s]['acc']):>6.3f}" for s in SB))
for sn in sets:
    c = R["meta"]["sets"][sn]; lad = c["ladder_cost"]; N, NF = R["meta"]["N"], R["meta"]["NF"]
    print(f"   cost {sn:<8} ladder nominal {sum(v['nominal'] for v in lad.values()) / N:.2e} followed {sum(v['followed'] for v in lad.values()) / N:.2e} per sequence;"
          f" flat nominal {c['flat_cost']['nominal'] / NF:.2e} followed {c['flat_cost']['followed'] / NF:.2e}; seconds per 1000 sequences: ladder {c['seconds']['ladder'] / N * 1000:.1f}, flat {c['seconds']['flat_first_NF'] / NF * 1000:.1f}, lazy {c['seconds']['lazy_record'] / N * 1000:.1f}")
rows = [r for k in K for r in R["seeds"][k]["withhold"]]
def mm(f):
    v = [f(r) for r in rows if f(r) is not None]                           # a stream that withheld nothing has no accuracy on withheld
    return (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v)))) if len(v) > 1 else (float("nan"), float("nan"))
print("\nwithholding with a floor of 0.5 (second half, G12P answers):", {n: tuple(round(v, 4) for v in mm(lambda r: r[n])) for n in ("coverage", "selective_accuracy", "always", "own_confidence_same_coverage", "accuracy_on_withheld")})
print("   withheld by state", np.round(np.mean([[v if v is not None else np.nan for v in r["withheld_by_state"]] for r in rows], 0), 3).tolist(), "share by state", np.round(np.mean([r["share_by_state"] for r in rows], 0), 3).tolist())

reach = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
if reach:
    print("\nreach of the ladder, from the rules and the library alone (36 instances of each rule):")
    for n, v in reach.items():
        print(f"   {n:<16} {v['class']:<7} by rung {v['instances_by_rung']}")
if "BLIND" in sets:
    print("BLIND by kind: excess / accuracy for GP_RESET and G12P, oracle accuracy, highest state reached")
    for kn in S0["BLIND"]["G"]["by_kind"]:
        print(f"   {kn:<16}" + "".join(f"{m(lambda r: r['BLIND'][s]['by_kind'][kn][0]):>9.3f} {m(lambda r: r['BLIND'][s]['by_kind'][kn][1]):>6.3f}" for s in ("GP_RESET", "G12P"))
              + f"{m(lambda r: r['BLIND']['ORC']['by_kind'][kn]):>9.3f}   {S0['BLIND']['max_rung_by_kind'][kn]}" + (f"   {reach[kn]['class']}" if reach and kn in reach else ""))

# ------------------------------------------------------------------ verdicts
V = []
def verdict(name, cond, note):
    V.append(bool(cond)); print(f"{'HELD  ' if cond else 'FAILED'} {name}: {note}")
each = lambda f: [float(f(R["seeds"][k])) for k in K]
acc = lambda sn, y, s: each(lambda r: r[sn][y]["by_state"][str(s)][1])
exs = lambda sn, y, s: each(lambda r: r[sn][y]["by_state"][str(s)][0])
ex = lambda sn, y: each(lambda r: r[sn][y]["excess"])
sub = lambda sn, y, i: m(lambda r: r[sn]["sub"][y]["excess" if i == 0 else "acc"])
rd = lambda v, n=3: np.round(v, n).tolist()
print("\nExpectations")
a1 = {sn: (acc(sn, "G12", 2), acc(sn, "G", 2)) for sn in ("FAR", "NEAR")}
verdict("H1", all(min(a) >= 0.65 and max(b) <= 0.25 for a, b in a1.values()),
        "one term away, accuracy where the ladder has grown twice, per seed: " + "; ".join(f"{sn} G12 {rd(a)} (each at least 0.65), G {rd(b)} (each at most 0.25)" for sn, (a, b) in a1.items()))
a2, b2 = acc("TWO", "G12", 3), acc("TWO", "G", 3)
verdict("H2", min(a2) >= 0.60 and max(b2) <= 0.25, f"two terms away, accuracy where the ladder has grown three times, per seed: G12 {rd(a2)} (each at least 0.60), G {rd(b2)} (each at most 0.25)")
d3 = {f"{sn}/{s}": [a - b for a, b in zip(acc(sn, "G12", s), acc(sn, "TOOL", s))] for sn, s in (("FAR", 2), ("NEAR", 2), ("TWO", 3))}
verdict("H3", all(abs(v) <= 0.03 for d in d3.values() for v in d), "the frozen network follows the regrown tool: G12 minus TOOL accuracy, per seed " + "; ".join(f"{n} {rd(d)}" for n, d in d3.items()) + " (each within 0.03)")
c4 = [R["seeds"][k]["combined4/GP_RESET"] - R["seeds"][k]["combined4/G12P"] for k in K]
verdict("H4", min(c4) >= 0.04, f"combined (ID, NOVEL, OUT, FAR): GP_RESET minus G12P per seed {rd(c4, 4)} (each at least 0.04); G12P {rd([R['seeds'][k]['combined4/G12P'] for k in K], 4)}")
n5 = [a - b for a, b in zip(ex("NEAR", "GP_RESET"), ex("NEAR", "G12P"))]; t5 = [a - b for a, b in zip(ex("TWO", "GP_RESET"), ex("TWO", "G12P"))]
verdict("H5", min(n5) >= 0.15 and min(t5) >= 0.03, f"new worlds: GP_RESET minus G12P per seed, NEAR {rd(n5)} (each at least 0.15), TWO {rd(t5)} (each at least 0.03)")
g6 = float(np.mean([a - b for a, b in zip(ex("BEYOND", "G12"), ex("BEYOND", "G"))])); p6 = [a - b for a, b in zip(ex("BEYOND", "G12P"), ex("BEYOND", "GP_RESET"))]
verdict("H6", g6 >= 0.10 and max(p6) <= 0.08, f"outside the library: G12 minus G {g6:+.3f} (at least +0.10); G12P minus GP_RESET per seed {rd(p6)} (each at most +0.08)")
DEV = [sn for sn in sets if sn != "BLIND"]
d7a = float(np.mean([sub(sn, "G12P", 1) - sub(sn, "GFP", 1) for sn in DEV])); d7b = float(np.mean([sub(sn, "TOOL", 1) - sub(sn, "FLAT", 1) for sn in DEV]))
verdict("H7", d7a >= -0.01 and d7b >= -0.015, f"ladder against flat space, accuracy, mean of {len(DEV)} sets: G12P minus GFP {d7a:+.4f} (at least -0.010); TOOL minus FLAT {d7b:+.4f} (at least -0.015)")
c8 = float(np.mean([sub(sn, "GFP", 0) - sub(sn, "G12P", 0) for sn in ("ID", "NOVEL", "OUT", "FAR")]))
c8b = float(np.mean([sub(sn, "GF", 0) - sub(sn, "G12P", 0) for sn in ("ID", "NOVEL", "OUT", "FAR")]))
verdict("H8", c8 >= 0.04 and c8b >= 0.015, f"system against system, combined excess on the first sequences: GFP minus G12P {c8:+.3f} (at least +0.04); GF minus G12P {c8b:+.3f} (at least +0.015)")
o9 = {sn: sub(sn, "G12", 0) - sub(sn, "GF", 0) for sn in ("FAR", "NEAR", "TWO")}; i9 = {sn: sub(sn, "GF", 0) - sub(sn, "G12", 0) for sn in ("ID", "NOVEL")}
verdict("H9", min(o9.values()) >= 0.2 and min(i9.values()) >= 0.08,
        f"without evidence weighting: G12 minus GF outside {({k: round(v, 3) for k, v in o9.items()})} (each at least +0.2); GF minus G12 inside {({k: round(v, 3) for k, v in i9.items()})} (each at least +0.08)")
N, NFq = R["meta"]["N"], R["meta"]["NF"]
lad = {sn: sum(v["followed"] for v in R["meta"]["sets"][sn]["ladder_cost"].values()) / N for sn in sets}; fl = {sn: R["meta"]["sets"][sn]["flat_cost"]["followed"] / NFq for sn in sets}
r10 = sum(lad[sn] for sn in ("ID", "NOVEL", "OUT", "FAR")) / sum(fl[sn] for sn in ("ID", "NOVEL", "OUT", "FAR")); w10 = max(lad[sn] / fl[sn] for sn in DEV)
verdict("H10", r10 <= 0.03 and w10 <= 0.5, f"trajectory-steps, ladder over flat: {r10:.4f} over ID, NOVEL, OUT, FAR (at most 0.03); largest on any designed set {w10:.3f} (at most 0.5)"
        + (f"; BLIND {lad['BLIND'] / fl['BLIND']:.3f} (reported)" if "BLIND" in sets else ""))
sh = m(lambda r: r["BEYOND"]["state_share"][4]); a11 = acc("BEYOND", "G12P", 4)
verdict("H11", sh >= 0.03 and max(a11) <= 0.25, f"BEYOND: share of positions announced as spent {sh:.3f} (at least 0.03); G12P's accuracy there per seed {rd(a11)} (each at most 0.25)")
t12, p12 = exs("FAR", "G12", 1), exs("FAR", "G12P", 1)
verdict("H12", min(t12) >= 4.0 and max(p12) <= 3.0 and min(p12) >= 1.5, f"FAR, first growth alive in a world it does not fit: excess per seed, G12 {rd(t12)} (each at least 4.0), G12P {rd(p12)} (each between 1.5 and 3.0)")
if "BLIND" in sets:
    b = float(np.mean([a - c for a, c in zip(ex("BLIND", "G12P"), ex("BLIND", "GP_RESET"))]))
    verdict("H13", b <= 0.05, f"BLIND: G12P minus GP_RESET {b:+.3f} (at most +0.05)")
    verdict("H14", b <= -0.03, f"BLIND: G12P minus GP_RESET {b:+.3f} (at most -0.03)")
    if reach:
        cl = [v["class"] for n, v in reach.items() if v["kind"] >= 20]
        verdict("H15", "within" in cl and "beyond" in cl, f"blind rules by reach: within {cl.count('within')}, partly {cl.count('partly')}, beyond {cl.count('beyond')} (at least one wholly within and one wholly beyond)")
        gain = lambda kn: m(lambda r: r["BLIND"]["GP_RESET"]["by_kind"][kn][0] - r["BLIND"]["G12P"]["by_kind"][kn][0])
        gi = [gain(n) for n, v in reach.items() if v["kind"] >= 20 and v["class"] == "within"]; go = [gain(n) for n, v in reach.items() if v["kind"] >= 20 and v["class"] == "beyond"]
        if gi and go:
            verdict("H16", np.mean(gi) >= 0.15 and np.mean(go) >= -0.12, f"blind rules, GP_RESET minus G12P by kind: wholly within reach {rd(gi)} (mean {np.mean(gi):+.3f}, at least +0.15); "
                    f"wholly beyond {rd(go)} (mean {np.mean(go):+.3f}, at least -0.12)")
        else:
            verdict("H16", False, "no blind rule wholly within reach, or none wholly beyond: the comparison cannot be made")
print(f"\n{sum(V)} of {len(V)} expectations held")

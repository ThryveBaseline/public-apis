"""ARC-13 tables and verdicts. python3 -s score13.py <analysis.json>

Every threshold is in TH and is stated in PREREG.md section 5."""
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1])); ST = R["streams"]; K = ("0", "1", "2"); BINS = R["bins"]
TOOLS = ("LADDER", "MEM", "MEMABS", "FULL"); SYS = ("G12", "G13", "P", "G12P", "G13P")
TH = {"h1_gap": 0.03, "h1_ladder": 0.15, "h2_two": 0.06, "h2_six": 0.15, "h3_zero": 0.03, "h3_one": 0.06, "h4_gap": 0.02, "h4_gain": 0.06, "h5": -0.12,
      "h6_cost": 0.05, "h6_acc": 0.03, "h7": 0.0, "h8_acc": 0.03, "h8_loss": 0.03, "h9_early": 0.02, "h9_late": 0.10, "h10_acc": 0.40, "h10_loss": -0.60,
      "h11_lo": 0.30, "h11_hi": 0.60, "h12_lo": 0.03, "h12_hi": 0.10, "h13_broad": 0.80, "h13_shift": 0.25, "h13_blind": 0.90, "h14": 0.45, "h14_over": 0.25,
      "h15": 2, "h16": 0.15, "h17": 0.30, "h19": -0.50}


def tv(sn, n, mn, i=0):
    c = ST[sn]["tools"].get(n, {}).get(mn); return c[i] if c else float("nan")


def sv(sn, n, mn, i=0):
    """Per-seed values of a system."""
    return [ST[sn]["seeds"][k][n][mn][i] if ST[sn]["seeds"][k][n].get(mn) else float("nan") for k in K]


def sm(sn, n, mn, i=0):
    return float(np.mean(sv(sn, n, mn, i)))


def pool(cells):
    """Pooled [accuracy, log loss, n] of cells, weighted by sequences."""
    cells = [c for c in cells if c]
    n = sum(c[2] for c in cells)
    return [sum(c[0] * c[2] for c in cells) / n, sum(c[1] * c[2] for c in cells) / n, n] if n else None


def curve(sns, cl, n, lo, hi=10 ** 9, seeds=False):
    """Pooled cell over streams and over the bins whose range lies within [lo, hi], for a class of laws."""
    out = []
    for sn in sns:
        if seeds:
            for k in K:
                cs = ST[sn]["seeds"][k]["curve_law"].get(cl, {}).get(n)
                out += [c for b, c in zip(BINS, cs) if b[0] >= lo and b[1] <= hi] if cs else []
        else:
            cs = ST[sn]["curve_law"].get(cl, {}).get(n)
            out += [c for b, c in zip(BINS, cs) if b[0] >= lo and b[1] <= hi] if cs else []
    return pool(out)


def f(v, d=3):
    return "  nan" if v is None or v != v else f"{v:.{d}f}"


def label(b):
    return str(b[0]) if b[0] == b[1] else (f"{b[0]}+" if b[1] > 10 ** 8 else f"{b[0]}-{b[1]}")


print("accuracy at positions 3..23 | log loss. Tools: LADDER MEM MEMABS FULL ORC. Systems (mean of 3 seeds): G12 G13 P G12P G13P")
for sn, r in ST.items():
    m = R["meta"]["streams"][sn]
    print(f"\n== {sn} ({r['N']} sequences): laws remembered {m['laws_remembered']}, templates {m['templates']}, tables consulted at the end {m['tables_consulted']} of {m['tables_held']} held")
    sh = r["share"]; st = r["steps"]
    print(f"   share of positions: tables in charge {sh['tabled']:.3f}, a remembered law in charge {sh['known']:.3f}; at rung 2 or above {sh['rung2plus'][0]:.3f} -> {sh['rung2plus'][1]:.3f}; spent {sh['spent'][0]:.3f} -> {sh['spent'][1]:.3f}")
    print("   trajectory-steps: LADDER " + f"{st['LADDER']:.3g}" + "".join(f"; {n} {sum(st[n]):.3g} (second half {st[n][1]:.3g})" for n in TOOLS[1:]) + f"; seconds {dict((a, round(b, 1)) for a, b in m['seconds'].items())}")
    rows = ["all", "first", "second", "last"] + [f"class/{c}/last" for c in sorted(set(r["class_of"].values()))] + [f"kind/{k}/last" for k in r["kinds"]]
    for mn in rows:
        if not ST[sn]["tools"]["LADDER"].get(mn):
            continue
        extra = f"  [{r['class_of'][mn.split('/')[1]]}]" if mn.startswith("kind/") else ""
        print(f"   {mn:<30}{ST[sn]['tools']['LADDER'][mn][2]:>5} | " + " ".join(f(tv(sn, n, mn)) for n in TOOLS + ("ORC",)) + " | " + " ".join(f(sm(sn, n, mn)) for n in SYS)
              + " || " + " ".join(f(tv(sn, n, mn, 1)) for n in TOOLS + ("ORC",)) + " | " + " ".join(f(sm(sn, n, mn, 1)) for n in SYS) + extra)
    w = r["where"]
    for wn in ("tabled", "known", "grown", "rest"):
        if w[wn]["LADDER"]:
            line = f"   accuracy where {wn:<7} ({w[wn]['LADDER'][1]:>6} positions): " + " ".join(f"{n} {f(w[wn][n][0])}" for n in w[wn] if w[wn][n])
            if wn != "rest":
                line += " | " + " ".join(f"{n} {f(float(np.mean([ST[sn]['seeds'][k]['where'][wn][n][0] for k in K])))}" for n in SYS)
            print(line)
    if "after_switch" in r:
        print("   new kinds after the switch, accuracy by sequences since the switch:")
        for n in list(r["after_switch"]):
            print(f"      {n:<7}" + "  ".join(f"{wn} {f(c[0]) if c else 'nan'}" for wn, c in r["after_switch"][n].items()))
        for n in ("G12P", "G13P"):
            print(f"      {n:<7}" + "  ".join(f"{wn} {f(float(np.mean([ST[sn]['seeds'][k]['after_switch'][n][wn][0] for k in K])) if r['after_switch']['LADDER'][wn] else float('nan'))}" for wn in r["after_switch"]["LADDER"]))
print("\nlearning curves: accuracy by earlier sightings of the same law (tools; then G12 and G13, mean of seeds)")
groups = {"BROAD": [s for s in ST if s.startswith("BROAD")], "BLIND": ["BLIND"]}
if "BLIND2" in ST:
    groups["BLIND2"] = ["BLIND2"]
for gn, sns in groups.items():
    for cl in sorted({c for s in sns for c in ST[s]["curve_law"]}):
        print(f"   {gn} / {cl}")
        print("      sightings      n   " + "".join(f"{n:>8}" for n in TOOLS + ("ORC", "G12", "G13")))
        for b in BINS:
            c0 = curve(sns, cl, "LADDER", b[0], b[1])
            if not c0:
                continue
            vals = [curve(sns, cl, n, b[0], b[1]) for n in TOOLS + ("ORC",)] + [curve(sns, cl, n, b[0], b[1], seeds=True) for n in ("G12", "G13")]
            print(f"      {label(b):<10}{c0[2]:>6}   " + "".join(f"{f(v[0]) if v else '  nan':>8}" for v in vals))
print("\nfirst sighting of a law from a family of 36, by earlier sightings of its kind (BROAD streams)")
print("      kind seen      n   " + "".join(f"{n:>8}" for n in TOOLS + ("ORC",)))
for i, b in enumerate(BINS):
    cs = {n: pool([ST[s]["curve_kind_first"][n][i] for s in groups["BROAD"] if n in ST[s]["curve_kind_first"]]) for n in TOOLS + ("ORC",)}
    if cs["LADDER"]:
        print(f"      {label(b):<10}{cs['LADDER'][2]:>6}   " + "".join(f"{f(cs[n][0]) if cs[n] else '  nan':>8}" for n in cs))

# ---------------------------------------------------------------- verdicts (PREREG.md section 5)
BR = groups["BROAD"]; V = []


def verdict(name, ok, text):
    V.append((name, None if ok is None else bool(ok))); print(f"{name:<4} {'void  ' if ok is None else ('HELD  ' if ok else 'FAILED')} {text}")


def cv(sns, cl, n, lo, hi=10 ** 9, seeds=False, i=0):
    c = curve(sns, cl, n, lo, hi, seeds); return c[i] if c else float("nan")


def each(sn, a, b, mn, i=0):
    """Per-seed differences a minus b of two systems."""
    return [x - y for x, y in zip(sv(sn, a, mn, i), sv(sn, b, mn, i))]


def rules_of(sn, classes):
    return [k for k in ST[sn]["kinds"] if ST[sn]["class_of"][k] in classes]


def mean_rules(sn, classes, fn):
    ks = rules_of(sn, classes); return (float(np.mean([fn(f"kind/{k}/last") for k in ks])) if ks else None), len(ks)


print("\nverdicts")
m6, o6, l6 = cv(BR, "language", "MEM", 6), cv(BR, "language", "ORC", 6), cv(BR, "language", "LADDER", 6)
verdict("H1", m6 >= o6 - TH["h1_gap"] and l6 <= o6 - TH["h1_ladder"],
        f"laws in the language met 6 or more times before, BROAD: MEM {m6:.3f}, oracle {o6:.3f} (needed within {TH['h1_gap']}); LADDER {l6:.3f} (needed {TH['h1_ladder']} or more below the oracle)")
m0, m2, m610 = cv(BR, "language", "MEM", 0, 0), cv(BR, "language", "MEM", 2, 2), cv(BR, "language", "MEM", 6, 10)
verdict("H2", m2 - m0 >= TH["h2_two"] and m610 - m0 >= TH["h2_six"],
        f"MEM by earlier sightings of the law: none {m0:.3f}, two {m2:.3f}, six to ten {m610:.3f} (needed +{TH['h2_two']} and +{TH['h2_six']} over none)")
a0, a1, b1 = cv(BR, "language", "MEMABS", 0, 0), cv(BR, "language", "MEMABS", 1, 1), cv(BR, "language", "MEM", 1, 1)
verdict("H3", a0 - m0 >= TH["h3_zero"] and a1 - b1 >= TH["h3_one"],
        f"MEMABS minus MEM on laws never met {a0 - m0:+.3f} (needed {TH['h3_zero']:+}); met once {a1 - b1:+.3f} (needed {TH['h3_one']:+})")
gap = max(abs(g - tv(sn, "FULL", "second")) for sn in BR for g in sv(sn, "G13", "second")); gain = min(min(each(sn, "G13", "G12", "second")) for sn in BR)
verdict("H4", gap <= TH["h4_gap"] and gain >= TH["h4_gain"],
        f"second half of BROAD streams: largest gap between G13 and FULL {gap:.3f} (needed at most {TH['h4_gap']}); smallest G13 minus G12 {gain:+.3f} (needed {TH['h4_gain']:+})")
d5 = [d for sn in BR for d in each(sn, "G13P", "G12P", "second", 1)]
verdict("H5", max(d5) <= TH["h5"], f"log loss, G13P minus G12P, second half of BROAD streams, by stream and seed: {[round(d, 3) for d in d5]} (needed at most {TH['h5']} each)")
d6 = [d for sn in BR for d in each(sn, "G13P", "G12P", "class/grammar/last", 1)]
a6 = [g - tv(sn, "ORC", "class/grammar/last") for sn in BR for g in sv(sn, "G13", "class/grammar/last")]
verdict("H6", min(d6) >= TH["h6_cost"] and min(a6) >= -TH["h6_acc"],
        f"the price on the grammar's kinds, last quarter of BROAD: log loss G13P minus G12P {[round(d, 3) for d in d6]} (a cost of at least {TH['h6_cost']} expected); G13 accuracy minus the oracle's, smallest {min(a6):+.3f} (needed at least {-TH['h6_acc']})")
d7 = each("INSIDE", "G13P", "G12P", "second", 1)
verdict("H7", max(d7) <= TH["h7"], f"INSIDE, log loss G13P minus G12P, second half: {[round(d, 3) for d in d7]} (needed at most {TH['h7']} each)")
f8 = tv("ONCE", "FULL", "class/fresh/last") - tv("ONCE", "LADDER", "class/fresh/last"); d8 = each("ONCE", "G13P", "G12P", "second", 1); t8 = R["meta"]["streams"]["ONCE"]["tables_consulted"]
verdict("H8", f8 >= -TH["h8_acc"] and max(d8) <= TH["h8_loss"] and t8 == 0,
        f"ONCE: FULL minus LADDER on fresh laws, last quarter {f8:+.3f} (needed at least {-TH['h8_acc']}); log loss G13P minus G12P, second half {[round(d, 3) for d in d8]} (needed at most +{TH['h8_loss']} each); tables consulted {t8} (needed 0)")
aft = ST["SHIFT"]["after_switch"]; w9 = lambda wn: aft["MEMABS"][wn][0] - aft["LADDER"][wn][0] if aft["LADDER"][wn] else float("nan")
e9, l9 = w9("0-99"), w9("250-499")                         # a window is empty only in a rehearsal on a short stream
verdict("H9", None if np.isnan(e9 + l9) else (e9 >= -TH["h9_early"] and l9 >= TH["h9_late"]),
        f"SHIFT, new kinds, MEMABS minus LADDER: first 100 sequences after the switch {e9:+.3f} (needed at least {-TH['h9_early']}); sequences 250 to 499 {l9:+.3f} (needed {TH['h9_late']:+})")
t10 = tv("BLIND", "FULL", "class/outside_one/last") - tv("BLIND", "MEMABS", "class/outside_one/last"); g10 = each("BLIND", "G13", "G12", "class/outside_one/last"); s10 = each("BLIND", "G13P", "G12P", "class/outside_one/last", 1)
verdict("H10", t10 >= TH["h10_acc"] and min(g10) >= TH["h10_acc"] and max(s10) <= TH["h10_loss"],
        f"BLIND, the two rules that are one law each, last quarter: FULL minus MEMABS {t10:+.3f}; G13 minus G12 {[round(d, 3) for d in g10]} (needed {TH['h10_acc']:+} each); log loss G13P minus G12P {[round(d, 3) for d in s10]} (needed at most {TH['h10_loss']})")
lo11, hi11 = cv(["BLIND"], "outside_one", "FULL", 0, 10), cv(["BLIND"], "outside_one", "FULL", 51)
verdict("H11", lo11 <= TH["h11_lo"] and hi11 >= TH["h11_hi"], f"BLIND, same rules, FULL by earlier sightings: up to ten {lo11:.3f} (needed at most {TH['h11_lo']}); more than fifty {hi11:.3f} (needed at least {TH['h11_hi']})")
d12 = {c: tv("BLIND", "FULL", f"class/{c}/last") - tv("BLIND", "LADDER", f"class/{c}/last") for c in ("outside_few", "outside_many", "outside_second")}
verdict("H12", all(-TH["h12_lo"] <= d <= TH["h12_hi"] for d in d12.values()),
        f"BLIND, rules outside the language with several laws or using the earlier state, FULL minus LADDER, last quarter: {dict((c, round(d, 3)) for c, d in d12.items())} (needed between {-TH['h12_lo']} and {TH['h12_hi']:+})")
r13 = {sn: sum(ST[sn]["steps"]["FULL"]) / ST[sn]["steps"]["LADDER"] for sn in BR + ["SHIFT", "BLIND"]}
verdict("H13", all(r13[sn] <= TH["h13_broad"] for sn in BR) and r13["SHIFT"] <= TH["h13_shift"] and r13["BLIND"] <= TH["h13_blind"],
        f"trajectory-steps, FULL over LADDER: {dict((sn, round(v, 3)) for sn, v in r13.items())} (needed at most {TH['h13_broad']} on BROAD, {TH['h13_shift']} on SHIFT, {TH['h13_blind']} on BLIND)")
w14 = ST["BLIND"]["where"]["tabled"]; wf = w14["FULL"][0] if w14["FULL"] else float("nan"); wg = float(np.mean([ST["BLIND"]["seeds"][k]["where"]["tabled"]["G13"][0] for k in K])) if w14["FULL"] else float("nan")
wl = w14["LADDER"][0] if w14["LADDER"] else float("nan")
verdict("H14", wf >= TH["h14"] and wg >= TH["h14"] and wf - wl >= TH["h14_over"],
        f"BLIND, positions where the tables are in charge: accuracy FULL {wf:.3f}, G13 {wg:.3f} (needed at least {TH['h14']} each); LADDER there {wl:.3f} (FULL needed at least {TH['h14_over']} above it)")
if "BLIND2" in ST:
    S2 = ST["BLIND2"]; ks = [k for k in S2["kinds"] if S2["class_of"][k] != "grammar"]; MC = R["meta"]["classes"]
    print("\nnew blind rules: vetting", R["meta"].get("vetting_new"))
    print("new blind rules kept, class and distinct laws:", {k: (S2["class_of"][k], MC[k]["distinct_laws"], "first-order" if MC[k]["first_order"] else "uses y") for k in ks})
    dt = lambda mn: tv("BLIND2", "FULL", mn) - tv("BLIND2", "LADDER", mn)
    dg = lambda mn: float(np.mean(each("BLIND2", "G13", "G12", mn)))
    dl = lambda mn: float(np.mean(each("BLIND2", "G13P", "G12P", mn, 1)))
    reach = rules_of("BLIND2", ("language", "outside_one")); n_all = len(ks)
    verdict("H15", len(reach) >= TH["h15"], f"new blind rules within reach of memory or tables (in the language, or one law outside it): {len(reach)} of {n_all} (expected at least {TH['h15']})")
    v, n = mean_rules("BLIND2", ("language",), dt); vg, _ = mean_rules("BLIND2", ("language",), dg)
    verdict("H16", None if n == 0 else (v >= TH["h16"] and vg >= TH["h16"] - 0.03), f"new blind rules in the language ({n}): FULL minus LADDER {f(v)}, G13 minus G12 {f(vg)}, last quarter, mean over rules (needed {TH['h16']:+})")
    v, n = mean_rules("BLIND2", ("outside_one",), dt); vg, _ = mean_rules("BLIND2", ("outside_one",), dg)
    verdict("H17", None if n == 0 else (v >= TH["h17"] and vg >= TH["h17"] - 0.03), f"new blind rules that are one law outside the language ({n}): FULL minus LADDER {f(v)}, G13 minus G12 {f(vg)}, last quarter, mean over rules (needed {TH['h17']:+})")
    rest = rules_of("BLIND2", ("outside_few", "outside_many", "outside_second", "partly")); dr = [dt(f"kind/{k}/last") for k in rest]
    verdict("H18", None if not rest else all(-TH["h12_lo"] <= d <= TH["h12_hi"] for d in dr), f"the other new blind rules ({len(rest)}): FULL minus LADDER, last quarter, each {[round(d, 3) for d in dr]} (needed between {-TH['h12_lo']} and {TH['h12_hi']:+})")
    tot = dl("last"); need = TH["h19"] * len(reach) / (n_all + 2)
    verdict("H19", tot <= need if reach else abs(tot) <= 0.05, f"whole BLIND2 stream, last quarter, log loss G13P minus G12P {tot:+.3f} (needed at most {need:+.3f} = {TH['h19']} for each rule within reach, over {n_all + 2} kinds" + ("" if reach else "; with none within reach, needed within 0.05") + ")")
held = sum(1 for _, v in V if v); void = sum(1 for _, v in V if v is None)
print(f"\n{held} of {len(V) - void} expectations held" + (f" ({void} void)" if void else "") + ("" if "BLIND2" in ST else "; H15 to H19 need the new blind rules"))

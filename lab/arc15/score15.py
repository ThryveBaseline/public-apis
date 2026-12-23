"""ARC-15 tables and verdicts. python3 -s score15.py <analysis.json>

Every threshold is in TH and is stated in PREREG.md section 5."""
import json
import re
import sys

import numpy as np

R = json.load(open(sys.argv[1])); ST = R["streams"]; META = {s["name"]: s for s in R["meta"]["streams"]}; MODES = R["meta"]["modes"]
NAN = float("nan")


def grp(sn, mode, g):
    return ST[sn][mode]["groups"].get(g, {"n": 0})


def out(sn, mode, g, arm):
    d = grp(sn, mode, g); return d[arm]["out"] if arm in d else NAN


def gain(sn, mode, g, a="INV", b="BASE"):
    return out(sn, mode, g, a) - out(sn, mode, g, b)


def right(sn, mode, k, what="box"):
    r = ST[sn][mode]["right"].get(k); return min(x[what] for x in r) if r else 0.0


def kinds(sn, cls=None):
    return [k for k, c in zip(META[sn]["kinds"], META[sn]["cls"]) if c != "language" and (cls is None or c == cls)]


def table():
    print(f"{'stream':<9}{'mode':<7}| outside, kinds that miss a term: BASE   BIG   INV GIVEN   ORC | INV-BASE [interval]      | language kinds INV-BASE | adopted INV, NULL | best NULL | seconds BASE BIG INV")
    for sn in ST:
        for mode in MODES:
            D = ST[sn][mode]; g = "missing" if grp(sn, mode, "missing")["n"] else "all"; iv = grp(sn, mode, g)["diff_out"]["INV-BASE"]; lv = grp(sn, mode, "language")["diff_out"]["INV-BASE"]
            bn = max([b["evidence"] for b in D["arms"]["NULL"]["best"]], default=NAN)
            print(f"{sn:<9}{mode:<7}| {'':>32}" + " ".join(f"{out(sn, mode, g, a):5.3f}" for a in ("BASE", "BIG", "INV", "GIVEN", "ORC")) + f" | {iv[0]:+.3f} [{iv[1]:+.3f}, {iv[2]:+.3f}] | {lv[0]:+.3f} [{lv[1]:+.3f}, {lv[2]:+.3f}] | "
                  f"{len(D['arms']['INV']['adopted']):>2} {len(D['arms']['NULL']['adopted']):>2} | {bn:5.1f} of {D['arms']['NULL']['threshold']:.1f} | {D['sec']['BASE']:.0f} {D['sec']['BIG']:.0f} {D['sec']['INV']:.0f}")
    print()
    for sn in ST:
        for k in kinds(sn):
            row = f"{sn:<9}{k[:34]:<35}"
            for mode in MODES:
                D = ST[sn][mode]; r = D["right"].get(k)
                row += f"| {mode}: {out(sn, mode, k, 'BASE'):.3f} -> {out(sn, mode, k, 'INV'):.3f} (given {out(sn, mode, k, 'GIVEN'):.3f}, oracle {out(sn, mode, k, 'ORC'):.3f})  " + (f"{r[0]['member'][:26]:<27} box {right(sn, mode, k):.3f} window {right(sn, mode, k, 'window'):.3f} " if r else f"{'-':<27} {'':<22}")
            print(row)
    if "blind" in R:
        print("\nblind quantities, class from the formula alone" + (f"; dropped by the build: {R['meta'].get('blind_dropped')}" if R["meta"].get("blind_dropped") else "; none dropped by the build"))
        for nm, r in R["blind"]["kept"].items():
            print(f"   {nm:<32}{r['class']:<9} language {r['language']:.3f}  term {r['term']:.3f} ({r['term_member']})" + (f"  family {r['family']:.3f} ({r['family_name']})" if r["ranged"] else "") + f"  | not used for the class: library leaves {r['library_share']:.2f}, best candidate with the library out {r['term_library_out']:.3f}")


TH = {"ident": 0.98, "h2_null": 1, "h3_ident": 10, "h3_dial": 0.03, "h3_dials": 3, "h4_gain": 0.20, "h5_terms": 9, "h6_fams": 8, "h7_term": 20, "h7_family": 12, "h8_gain": 0.15, "h8_over": 0.07,
      "h9_ratio": 0.70, "h10_all": 11, "h10_shared": 5, "h11_diff": 4, "h13_lo": -0.03, "h13_hi": 0.03, "h13_worst": -0.10, "h14_lo": -0.10, "h14_hi": 0.05, "h15_share": 0.5, "h16_gain": 0.10,
      "h17_band": 0.08, "h18_gain": 0.10, "h18_share": 0.65, "h19_gain": 0.05, "h20_gain": 0.10, "h21_share": 0.5, "min_kinds": 3}
CORE = ["BROAD", "DIAL", "CONST", "PLANT1", "PLANT2", "PLANT3"]
BL = R.get("blind", {}).get("kept", {})


def cls_of(sn, k):
    return dict(zip(META[sn]["kinds"], META[sn]["cls"]))[k]


def per_system(sn, k):
    c = cls_of(sn, k); return c == "family" or (c == "blind" and BL[k]["ranged"])


def agree(sn, mode, k):
    """how well the best adopted member stands for the kind's term on the box: the worst draw, or the median of five when the dial differs by system"""
    r = ST[sn][mode]["right"].get(k)
    return 0.0 if not r else float(np.median([x["box"] for x in r])) if per_system(sn, k) else min(x["box"] for x in r)


def ident(sn, mode, k):
    return agree(sn, mode, k) >= TH["ident"]


def held(sn, mode, k):
    r = ST[sn][mode]["right"].get(k)
    if not r:
        return None
    kinds_ = [x["held_by"] for x in r]; return max(set(kinds_), key=kinds_.count)


def mgain(sn, mode, a="INV"):
    return gain(sn, mode, "missing", a)


def blind_cases(classes):
    return [(sn, k) for sn in ST if META[sn].get("cohort") for k in kinds(sn) if BL[k]["class"] in classes]


def verdicts():
    out = []

    def say(h, ok, text, void=False):
        out.append((h, None if void else bool(ok))); print(f"{h:<4} {'void  ' if void else 'held  ' if ok else 'FAILED'}  {text}")
    S = [s for s in ST]; lab = [s for s in S if not META[s].get("cohort")]
    a = [len(ST["INSIDE"][m]["arms"]["INV"]["adopted"]) for m in MODES]; same = all(grp("INSIDE", m, "all")["INV"] == grp("INSIDE", m, "all")["BASE"] for m in MODES)
    say("H1", sum(a) == 0 and same, f"INSIDE: INV adopted {a} (shared, spread); its scores equal BASE's: {same}; best evidence {[max([b['evidence'] for b in ST['INSIDE'][m]['arms']['INV']['best']], default=NAN) for m in MODES]} of {ST['INSIDE']['shared']['arms']['INV']['threshold']:.1f}")
    nn = {(s, m): len(ST[s][m]["arms"]["NULL"]["adopted"]) for s in S for m in MODES}; best = max(b["evidence"] for s in S for m in MODES for b in ST[s][m]["arms"]["NULL"]["best"])
    say("H2", sum(nn.values()) <= TH["h2_null"], f"NULL adopted {sum(nn.values())} over {len(nn)} stream-modes ({sum(ST[s][m]['arms']['NULL']['searches'] for s in S for m in MODES)} searches); its best evidence {best:.1f}; where: {[k for k, v in nn.items() if v]}")
    c3 = [(s, m, k, agree(s, m, k)) for s in ("CONST", "NOISElo") for m in MODES for k in kinds(s)]; dials = []
    for s in ("CONST", "NOISElo"):
        for m in MODES:
            mm = re.match(r"^sin\(([0-9.]+)\*x3\)$", (ST[s][m]["right"].get("sin-3.3") or [{"member": ""}])[0]["member"]); dials.append(float(mm.group(1)) if mm else NAN)
    n3 = sum(v >= TH["ident"] for *_, v in c3); nd = sum(abs(d - 3.3) <= TH["h3_dial"] for d in dials)
    say("H3", n3 >= TH["h3_ident"] and nd >= TH["h3_dials"], f"CONST and NOISElo: {n3} of {len(c3)} kinds identified (least agreement {min(v for *_, v in c3):.3f}); dial found for sin(3.3 x3): {dials}, {nd} of 4 within {TH['h3_dial']}")
    g4 = [mgain("CONST", m) for m in MODES]; say("H4", min(g4) >= TH["h4_gain"], f"CONST, kinds that miss a term, INV-BASE outside: {g4[0]:+.3f} shared, {g4[1]:+.3f} spread")
    pt = [(s, m, k, agree(s, m, k)) for s in ("PLANT1", "PLANT2", "PLANT3") for m in MODES for k in kinds(s, "term")]; n5 = sum(v >= TH["ident"] for *_, v in pt)
    say("H5", n5 >= TH["h5_terms"], f"planted terms identified: {n5} of {len(pt)}; agreement {[round(v, 3) for *_, v in pt]}")
    pf = [(s, m, k, any(c["kind"] == "family" and c["name"] == k[2:] for c in ST[s][m]["arms"]["INV"]["classes"]), agree(s, m, k)) for s in ("PLANT1", "PLANT2", "PLANT3") for m in MODES for k in kinds(s, "family")]
    say("H6", sum(x[3] for x in pf) >= TH["h6_fams"], f"planted families adopted as a FAMILY of that name: {sum(x[3] for x in pf)} of {len(pf)}; median agreement of its members with five draws {[round(x[4], 3) for x in pf]}")
    ct = [(s, m, k, held(s, m, k)) for s in ("CONST", "NOISElo", "PLANT1", "PLANT2", "PLANT3") for m in MODES for k in kinds(s, "term")]
    cf = [(s, m, k, held(s, m, k)) for s in ("DIAL", "PLANT1", "PLANT2", "PLANT3") for m in MODES for k in kinds(s, "family")]; n7a, n7b = sum(x[3] == "term" for x in ct), sum(x[3] == "family" for x in cf)
    say("H7", n7a >= TH["h7_term"] and n7b >= TH["h7_family"], f"one number for the fleet read as a TERM: {n7a} of {len(ct)}; a dial per system read as a FAMILY: {n7b} of {len(cf)}; misread: {[x[:3] for x in ct if x[3] != 'term'] + [x[:3] for x in cf if x[3] != 'family']}")
    gi = np.mean([mgain(s, m) for s in CORE for m in MODES]); gb = np.mean([mgain(s, m, "BIG") for s in CORE for m in MODES])
    say("H8", gi >= TH["h8_gain"] and gi - gb >= TH["h8_over"], f"six streams, both modes, kinds that miss a term, outside: INV-BASE {gi:+.3f}, BIG-BASE {gb:+.3f}, INV-BIG {gi - gb:+.3f}")
    gg = np.mean([mgain(s, m, "GIVEN") for s in CORE for m in MODES]); say("H9", gi >= TH["h9_ratio"] * gg, f"same streams: INV-BASE {gi:+.3f} against GIVEN-BASE {gg:+.3f} (ratio {gi / gg:.2f})")
    am = [(s, m, k, agree(s, m, k)) for s in ("AMBIG1", "AMBIG2") for m in MODES for k in kinds(s)]; n10 = sum(v >= TH["ident"] for *_, v in am); n10s = sum(v >= TH["ident"] for _, m, _, v in am if m == "shared")
    say("H10", n10 >= TH["h10_all"] and n10s >= TH["h10_shared"], f"terms with a twin identified: {n10} of {len(am)}, {n10s} of {len(am) // 2} under a shared window; agreement {[round(v, 3) for *_, v in am]}")
    allk = [(s, k) for s in lab if s != "INSIDE" for k in kinds(s) if cls_of(s, k) in ("term", "family")]; ni = {m: sum(ident(s, m, k) for s, k in allk) for m in MODES}
    say("H11", abs(ni["shared"] - ni["spread"]) <= TH["h11_diff"], f"lab-written kinds identified: {ni['shared']} of {len(allk)} with a shared window, {ni['spread']} with windows spread")
    gn = {m: [mgain(s, m) for s in ("NOISElo", "CONST", "NOISEhi")] for m in MODES}; idn = [ident("NOISEhi", m, "sin-3.3") for m in MODES]
    say("H12", all(g[0] > g[1] > g[2] > 0 for g in gn.values()) and all(idn), f"gain at noise 0.03 / 0.1 / 0.3: shared {[round(v, 3) for v in gn['shared']]}, spread {[round(v, 3) for v in gn['spread']]}; sin(3.3 x3) identified at 0.3: {idn}")
    lg = [gain(s, m, "language") for s in lab if s != "INSIDE" for m in MODES]
    say("H13", TH["h13_lo"] <= np.mean(lg) <= TH["h13_hi"] and min(lg) >= TH["h13_worst"], f"kinds inside the language, INV-BASE outside: mean {np.mean(lg):+.3f}, range {min(lg):+.3f} to {max(lg):+.3f} over {len(lg)} stream-modes")
    sm = [gain("BROAD", m, "smooth*") for m in MODES]; say("H14", all(TH["h14_lo"] <= v <= TH["h14_hi"] for v in sm), f"the quantity no candidate equals (BROAD): {sm[0]:+.3f} shared, {sm[1]:+.3f} spread")
    if not BL:
        return out
    reach, beyond, soft = blind_cases(("term", "family")), blind_cases(("beyond",)), blind_cases(("beyond", "near")); few = TH["min_kinds"]
    print(f"     blind kinds by class: " + ", ".join(f"{c} {len(blind_cases((c,)))}" for c in ("language", "term", "family", "near", "beyond")))
    idr = {m: [ident(s, m, k) for s, k in reach] for m in MODES}
    say("H15", all(np.mean(v) >= TH["h15_share"] for v in idr.values()) if reach else False, f"blind kinds within reach identified: {[int(sum(v)) for v in idr.values()]} of {len(reach)} (shared, spread)", len(reach) < few)
    gr = {m: [gain(s, m, k) for s, k in reach] for m in MODES}; gbd = {m: [gain(s, m, k) for s, k in beyond] for m in MODES}
    say("H16", all(np.mean(v) >= TH["h16_gain"] for v in gr.values()) if reach else False, "their mean gain: " + ", ".join(f"{np.mean(v):+.3f} {m}" for m, v in gr.items()) if reach else "none", len(reach) < few)
    say("H17", all(abs(np.mean(v)) <= TH["h17_band"] for v in gbd.values()) if beyond else False, "blind kinds beyond reach, mean gain: " + ", ".join(f"{np.mean(v):+.3f} {m}" for m, v in gbd.items()) if beyond else "none", len(beyond) < few)
    cases = [(gain(s, m, k) >= TH["h18_gain"]) == (BL[k]["class"] != "beyond") for s, k in reach + beyond for m in MODES]
    say("H18", np.mean(cases) >= TH["h18_share"] if cases else False, f"gain of {TH['h18_gain']} or more exactly when within reach: {int(sum(cases))} of {len(cases)} kind-modes", min(len(reach), len(beyond)) < few)
    labs = [s for s in S if META[s].get("cohort") == "lab"] or [s for s in S if META[s].get("cohort")]; g19 = {m: np.mean([mgain(s, m) for s in labs]) for m in MODES}
    say("H19", all(v >= TH["h19_gain"] for v in g19.values()), f"blind streams of the lab's authors ({len(labs)}), kinds that miss a term: " + ", ".join(f"{v:+.3f} {m}" for m, v in g19.items()))
    outs = [(s, k) for s in S if META[s].get("cohort") == "outside" for k in kinds(s)]; won = [(k, m, grp(s, m, k)["diff_out"]["INV-BASE"]) for s, k in outs for m in MODES]
    say("H20", any(iv[0] >= TH["h20_gain"] and iv[1] > 0 for _, _, iv in won), f"quantities by authors of other labs with a gain of {TH['h20_gain']} or more and an interval above zero: {sorted({k for k, _, iv in won if iv[0] >= TH['h20_gain'] and iv[1] > 0})} of {len(outs)}", not outs)
    worse = [grp(s, m, k)["INV"]["ll"] > grp(s, m, k)["BASE"]["ll"] for s, k in soft for m in MODES]
    say("H21", np.mean(worse) > TH["h21_share"] if worse else False, f"blind kinds near or beyond reach: INV's log loss outside is worse than BASE's in {int(sum(worse))} of {len(worse)} kind-modes", len(soft) < few)
    return out


def blind_table():
    if not BL:
        return
    print("\nblind kinds (outside hit rate, second half): class, cohort, then for each mode BASE -> INV (oracle), gain with interval, best adopted member and its agreement")
    for sn in ST:
        if META[sn].get("cohort"):
            for k in kinds(sn):
                row = f"  {k[:30]:<31}{BL[k]['class']:<9}{META[sn]['cohort']:<8}"
                for mode in MODES:
                    iv = grp(sn, mode, k)["diff_out"]["INV-BASE"]; r = ST[sn][mode]["right"].get(k)
                    row += f"| {mode}: {out(sn, mode, k, 'BASE'):.3f} -> {out(sn, mode, k, 'INV'):.3f} ({out(sn, mode, k, 'ORC'):.3f}) {iv[0]:+.3f} [{iv[1]:+.3f}, {iv[2]:+.3f}] " + (f"{r[0]['member'][:24]:<25}{agree(sn, mode, k):.3f} " if r else f"{'-':<25}      ")
                print(row)


if __name__ == "__main__":
    table(); blind_table(); print()
    v = verdicts(); print(f"\n{sum(x is True for _, x in v)} held, {sum(x is False for _, x in v)} failed, {sum(x is None for _, x in v)} void, of {len(v)}")

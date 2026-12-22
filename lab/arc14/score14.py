"""ARC-14 tables and verdicts. python3 -s score14.py <analysis.json>

Every threshold is in TH and is stated in PREREG.md section 5."""
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1])); ST = R["streams"]; K = ("0", "1", "2"); C = R["meta"]["classes"]
TOOLS = ("FULL", "INV", "NULL"); SYS = ("G13", "G14", "P", "G13P", "G14P")
OWN = 4                                                 # authors 1 to 4 are this lab's fresh instances; later authors are from other labs
TH = {"h2_cube": 0.25, "h2_ysq": 0.15, "h4": 1, "h5_n": 4, "h5_gain": 0.10, "h6_n": 3, "h6_gain": 0.25, "h7_stream": 0.15, "h7_n": 6, "h7_gain": 0.30, "h8": 0.80,
      "h9": 3, "h10": 0.60, "h11": 0.25, "h11_g": 0.22, "h12_lo": -0.04, "h12_hi": 0.06, "h13_lo": -0.03, "h13_hi": 0.20, "h14_gain": 0.15, "h14": 0.80,
      "h15": 0.30, "h16": -0.45, "h17": 0.03, "h18": 0.70, "h19": {"BLIND2": 1.6, "BLIND3": 2.0}, "h20": -0.04}


def tv(sn, n, mn, i=0):
    c = ST[sn]["tools"].get(n, {}).get(mn); return c[i] if c else float("nan")


def sv(sn, n, mn, i=0):
    return [ST[sn]["seeds"][k][n][mn][i] if ST[sn]["seeds"][k][n].get(mn) else float("nan") for k in K]


def sm(sn, n, mn, i=0):
    return float(np.mean(sv(sn, n, mn, i)))


def f(v, d=3):
    return "  nan" if v is None or v != v else f"{v:.{d}f}"


def rules(sn, pick):
    """Names of the stream's rules (not the easy kinds) whose reach14 entry satisfies pick."""
    return [k for k in ST[sn]["kinds"] if k in C and pick(C[k])]


def gain(sn, k, a="INV", b="FULL"):
    return tv(sn, a, f"kind/{k}/last") - tv(sn, b, f"kind/{k}/last")


def gain_g(sn, k):
    return sm(sn, "G14", f"kind/{k}/last") - sm(sn, "G13", f"kind/{k}/last")


print("accuracy at positions 3..23 | log loss. Tools: FULL INV NULL ORC. Systems (mean of 3 seeds): G13 G14 P G13P G14P")
for sn, r in ST.items():
    st = r["steps"]; a = r["adopted"]; pl = R["meta"].get("planted", {}).get(sn)
    print(f"\n== {sn} ({r['N']} sequences)" + (f"; planted term {pl[1]}" if pl else ""))
    print("   state at the end: " + "; ".join(f"{n} laws {r['state'][n]['laws_remembered']}, templates {r['state'][n]['templates']}, tables {r['state'][n]['tables_consulted']} of {r['state'][n]['tables_held']}" for n in TOOLS))
    print("   trajectory-steps: " + "; ".join(f"{n} tool {st[n]['tool']:.3g} search {st[n]['search']:.3g} ({st[n]['seconds']:.0f} s, search {st[n]['search_seconds']:.0f} s)" for n in TOOLS))
    print(f"   identical to FULL: INV {r['identical_to_FULL']['INV']}, NULL {r['identical_to_FULL']['NULL']}; share of positions with an invented law in charge {r['share']['invented_in_charge']:.3f}; tables in charge FULL {r['share']['tabled']['FULL']:.3f}, INV {r['share']['tabled']['INV']:.3f}")
    for arm in ("INV", "NULL"):
        print(f"   {arm} searches: " + (" ".join(f"[at {q['at']}: unsolved {q['unsolved']}, usable {q['usable']}, best {q.get('best', float('nan'))}]" for q in r["searches"][arm]) or "none"))
        for t in a[arm]:
            print(f"      adopted at {t['at']:>5}: {t['term']:<34} evidence {t['evidence']:>6.1f}  explains {t['explains']:>3}  " + (("right: " + ", ".join(t["rules"])) if t["right"] else ("" if arm == "NULL" else "not a direction of any rule in the stream")))
    rows = ["all", "last"] + [f"class/{c}/last" for c in sorted(set(r["class_of"].values()))] + [f"kind/{k}/last" for k in r["kinds"]]
    for mn in rows:
        if not r["tools"]["FULL"].get(mn):
            continue
        k = mn.split("/")[1] if mn.startswith("kind/") else None
        extra = f"  [{r['class_of'][k]}" + (", tabular" if C.get(k, {}).get("tabular") else "") + (f", first right term at {r['first_right_term_at'][k]}" if k in r["first_right_term_at"] else "") + "]" if k else ""
        cols = TOOLS + (("ORC",) if "ORC" in r["tools"] else ())
        print(f"   {mn:<36}{r['tools']['FULL'][mn][2]:>5} | " + " ".join(f(tv(sn, n, mn)) for n in cols) + " | " + " ".join(f(sm(sn, n, mn)) for n in SYS)
              + " || " + " ".join(f(tv(sn, n, mn, 1)) for n in cols) + " | " + " ".join(f(sm(sn, n, mn, 1)) for n in SYS) + extra)
    w = r["where"]["invented"]
    if w["FULL"]:
        print(f"   where an invented law is in charge ({w['FULL'][1]} positions): " + " ".join(f"{n} {f(w[n][0])}" for n in w if w[n]) + " | "
              + " ".join(f"{n} {f(float(np.mean([r['seeds'][k]['where']['invented'][n][0] for k in K])))}" for n in SYS) + f" | weight on G14 {f(float(np.mean([r['seeds'][k]['weight_on_G14_where_invented'] for k in K])))}")
    for nm, d in r["after"].items():
        print(f"   {nm}, sequences after its first right term ({d['FULL'][2] if d['FULL'] else 0}): " + " ".join(f"{n} {f(d[n][0]) if d[n] else '  nan'}" for n in d) + " | "
              + " ".join(f"{n} {f(float(np.mean([r['seeds'][k]['after'][nm][n][0] for k in K])))}" for n in SYS if r["seeds"]["0"]["after"][nm][n]))
print("\nrule classes, from the rules alone (reach14): instances in the base language / needing one candidate term / beyond; distinct terms needed")
for k, c in sorted(C.items(), key=lambda kv: kv[1]["kind"]):
    print(f"   {k:<30} {c['class']:<9} base {c['base']:>2} term {c['term']:>2} beyond {c['beyond']:>2}  directions {c['directions']:>2}  {'tabular' if c['tabular'] else ('single ' if c['single'] else '       ')}  " + ", ".join(c["dirs_txt"][:3]))

# ---------------------------------------------------------------- verdicts (PREREG.md section 5)
V = []


def verdict(h, ok, text):
    V.append((h, ok)); print(f"{h:>4}  {'no verdict' if ok is None else ('HELD' if ok else 'FAILED'):<10} {text}")


def adopted(sn, arm="INV"):
    return ST[sn]["adopted"][arm]


def right_for(sn, k):
    return k in ST[sn]["first_right_term_at"]


print("\nverdicts")
a = adopted("BROAD"); need = {"cube", "ysq"}; got = {n for t in a if t["right"] for n in t["rules"]}
verdict("H1", need <= got and all(t["right"] for t in a) and len(a) == 2, f"BROAD adopted: {[t['term'] for t in a]} (expected exactly the two terms that cube and ysq need)")
verdict("H2", gain("BROAD", "cube") >= TH["h2_cube"] and gain("BROAD", "ysq") >= TH["h2_ysq"], f"BROAD last quarter, INV minus FULL: cube {gain('BROAD', 'cube'):+.3f} (needed {TH['h2_cube']:+}), ysq {gain('BROAD', 'ysq'):+.3f} (needed {TH['h2_ysq']:+})")
none = {sn: (len(adopted(sn)) == 0, ST[sn]["identical_to_FULL"]["INV"]) for sn in ("INSIDE", "ONCE")}
verdict("H3", all(a and b for a, b in none.values()), f"nothing to invent: {dict((sn, {'adopted nothing': a, 'identical to FULL': b}) for sn, (a, b) in none.items())}")
nn = sum(len(adopted(sn, "NULL")) for sn in ST)
verdict("H4", nn <= TH["h4"], f"shuffled candidates: {nn} terms adopted over all streams (expected at most {TH['h4']})")
PL = sorted(sn for sn in ST if sn.startswith("PLANT")); hit = [sn for sn in PL if right_for(sn, "planted")]
ga = [ST[sn]["after"]["planted"]["INV"][0] - ST[sn]["after"]["planted"]["FULL"][0] for sn in hit]; extra = sum(1 for sn in PL for t in adopted(sn) if not t["right"])
verdict("H5", (len(hit) >= TH["h5_n"] and min(ga) >= TH["h5_gain"]) if PL else None, f"planted terms adopted: {len(hit)} of {len(PL)} (needed {TH['h5_n']}); INV minus FULL on planted sequences after adoption: {[round(v, 3) for v in ga]} (each needed {TH['h5_gain']:+}); other terms adopted on those streams: {extra}")
sh = rules("BLIND", lambda c: c["class"] == "shared"); ok6 = [k for k in sh if right_for("BLIND", k)]; g6 = float(np.mean([gain("BLIND", k) for k in sh])) if sh else float("nan")
verdict("H6", len(ok6) >= TH["h6_n"] and g6 >= TH["h6_gain"], f"BLIND: right term adopted for {len(ok6)} of {len(sh)} rules that need one shared term (needed {TH['h6_n']}); their mean INV minus FULL, last quarter {g6:+.3f} (needed {TH['h6_gain']:+})")
sh = rules("BLIND2", lambda c: c["class"] == "shared"); big = [k for k in sh if gain("BLIND2", k) >= TH["h7_gain"]]; d7 = tv("BLIND2", "INV", "last") - tv("BLIND2", "FULL", "last")
verdict("H7", d7 >= TH["h7_stream"] and len(big) >= TH["h7_n"], f"BLIND2 whole stream, last quarter, INV minus FULL {d7:+.3f} (needed {TH['h7_stream']:+}); rules needing one shared term that gain at least {TH['h7_gain']}: {len(big)} of {len(sh)} (needed {TH['h7_n']})")
a = adopted("BLIND") + adopted("BLIND2"); pr = float(np.mean([t["right"] for t in a])) if a else float("nan")
verdict("H8", pr >= TH["h8"] if a else None, f"BLIND and BLIND2: {sum(t['right'] for t in a)} of {len(a)} adopted terms are a direction of a rule in the stream ({f(pr)}; needed {TH['h8']})")
if "BLIND3" in ST:
    B = "BLIND3"; allr = rules(B, lambda c: True); sh = rules(B, lambda c: c["class"] == "shared"); be = rules(B, lambda c: c["class"] == "beyond"); sp = rules(B, lambda c: c["class"] == "split")
    la = rules(B, lambda c: c["class"] == "language"); shn = [k for k in sh if not C[k]["tabular"]]; ben = [k for k in be if not C[k]["tabular"]]; lan = [k for k in la if not C[k]["tabular"]]
    print(f"      new rules: {len(allr)}; language {len(la)}, shared {len(sh)} (of which tabular {len(sh) - len(shn)}), split {len(sp)}, mixed {len(rules(B, lambda c: c['class'] == 'mixed'))}, beyond {len(be)} (of which tabular {len(be) - len(ben)})")
    for k in allr:
        print(f"         {k:<30} {C[k]['class']:<9}{'tabular ' if C[k]['tabular'] else '        '} FULL {f(tv(B, 'FULL', f'kind/{k}/last'))} INV {f(tv(B, 'INV', f'kind/{k}/last'))} ORC {f(tv(B, 'ORC', f'kind/{k}/last'))}  INV minus FULL {gain(B, k):+.3f}  G14 minus G13 {gain_g(B, k):+.3f}"
              + (f"  right term at {ST[B]['first_right_term_at'][k]}" if right_for(B, k) else ""))
    verdict("H9", len(sh) >= TH["h9"], f"new rules that need one shared term: {len(sh)} of {len(allr)} (expected at least {TH['h9']})")
    got = [k for k in shn if right_for(B, k)]
    verdict("H10", (len(got) >= TH["h10"] * len(shn)) if shn else None, f"new shared rules that are not tabular, whose right term was adopted: {len(got)} of {len(shn)} (needed {TH['h10']:.0%})")
    g = float(np.mean([gain(B, k) for k in shn])) if shn else float("nan"); gg = float(np.mean([gain_g(B, k) for k in shn])) if shn else float("nan")
    verdict("H11", (g >= TH["h11"] and gg >= TH["h11_g"]) if shn else None, f"the same rules, last quarter, mean over rules: INV minus FULL {f(g)} (needed {TH['h11']:+}), G14 minus G13 {f(gg)} (needed {TH['h11_g']:+})")
    g = float(np.mean([gain(B, k) for k in ben])) if ben else float("nan")
    verdict("H12", (TH["h12_lo"] <= g <= TH["h12_hi"]) if ben else None, f"new rules beyond one term that are not tabular ({len(ben)}): mean INV minus FULL {f(g)} (expected between {TH['h12_lo']:+} and {TH['h12_hi']:+})")
    g = float(np.mean([gain(B, k) for k in sp])) if sp else float("nan")
    verdict("H13", (TH["h13_lo"] <= g <= TH["h13_hi"]) if sp else None, f"new split rules ({len(sp)}): mean INV minus FULL {f(g)} (expected between {TH['h13_lo']:+} and {TH['h13_hi']:+})")
    pool = [(k, True) for k in shn] + [(k, False) for k in ben + lan]; agree = [k for k, want in pool if (gain(B, k) >= TH["h14_gain"]) == want]
    verdict("H14", (len(agree) >= TH["h14"] * len(pool)) if pool else None, f"class predicts outcome (gain of at least {TH['h14_gain']} if and only if the rule needs one shared term; tabular, split and mixed rules left out): {len(agree)} of {len(pool)} (needed {TH['h14']:.0%})")
    d = tv(B, "INV", "last") - tv(B, "FULL", "last"); need = TH["h15"] * len(shn) / (len(allr) + 2)
    verdict("H15", d >= need if shn else abs(d) <= 0.03, f"whole BLIND3 stream, last quarter, INV minus FULL {d:+.3f} (needed {need:+.3f} = {TH['h15']} for each shared rule that is not tabular, over {len(allr) + 2} kinds)")
    dl = sm(B, "G14P", "last", 1) - sm(B, "G13P", "last", 1); need = TH["h16"] * len(shn) / (len(allr) + 2)
    verdict("H16", dl <= need if shn else abs(dl) <= 0.05, f"whole BLIND3 stream, last quarter, log loss G14P minus G13P {dl:+.3f} (needed at most {need:+.3f})")
    a = adopted(B); pr = float(np.mean([t["right"] for t in a])) if a else float("nan")
    verdict("H18", pr >= TH["h18"] if a else None, f"BLIND3: {sum(t['right'] for t in a)} of {len(a)} adopted terms are a direction of a new rule ({f(pr)}; needed {TH['h18']})")
    who = {k: int(k[1:k.index("_")][:-1]) for k in allr}  # a rule is named <letter><author><position>_<name>, position one digit
    origin = {"this lab's fresh instances": [k for k in allr if who[k] <= OWN], "authors from other labs": [k for k in allr if who[k] > OWN]}
    for nm, ks in origin.items():
        won = [k for k in ks if gain(B, k) >= TH["h14_gain"]]
        print(f"      by origin, {nm}: {len(ks)} rules; classes {dict((c, sum(1 for k in ks if C[k]['class'] == c)) for c in sorted({C[k]['class'] for k in ks}))}; gain of at least {TH['h14_gain']}: {len(won)} {won}")
    out = origin["authors from other labs"]; won = [k for k in out if gain(B, k) >= TH["h14_gain"]]
    verdict("H21", (len(won) >= 1) if out else None, f"rules written by authors from other labs that gain at least {TH['h14_gain']}: {len(won)} of {len(out)} (expected at least one)")
BL = [sn for sn in ("BLIND", "BLIND2", "BLIND3") if sn in ST]
num = sum(ST[sn]["where"]["invented"]["INV"][0] * ST[sn]["where"]["invented"]["INV"][1] for sn in BL if ST[sn]["where"]["invented"]["INV"]); den = sum(ST[sn]["where"]["invented"]["INV"][1] for sn in BL if ST[sn]["where"]["invented"]["INV"])
gnum = sum(float(np.mean([ST[sn]["seeds"][k]["where"]["invented"]["G14"][0] for k in K])) * ST[sn]["where"]["invented"]["INV"][1] for sn in BL if ST[sn]["where"]["invented"]["INV"])
verdict("H17", (abs(gnum / den - num / den) <= TH["h17"]) if den else None, f"blind streams, positions where an invented law is in charge ({den}): INV {f(num / den if den else None)}, G14 {f(gnum / den if den else None)} (needed within {TH['h17']})")
T2 = [sn for sn in ("BLIND2", "BLIND3") if sn in ST]; ratio = {sn: (ST[sn]["steps"]["INV"]["tool"] + ST[sn]["steps"]["INV"]["search"]) / ST[sn]["steps"]["FULL"]["tool"] for sn in T2}
verdict("H19", all(v <= TH["h19"][sn] for sn, v in ratio.items()), f"trajectory-steps, INV with its searches over FULL: {dict((sn, round(v, 2)) for sn, v in ratio.items())} (needed at most {TH['h19']})")
tot = [0.0, 0.0, 0]
for sn in T2:
    for k in ST[sn]["kinds"]:
        if k in ("static", "haw") or C.get(k, {}).get("class") == "language":
            c1, c0 = ST[sn]["tools"]["INV"][f"kind/{k}/last"], ST[sn]["tools"]["FULL"][f"kind/{k}/last"]; tot[0] += c1[0] * c1[2]; tot[1] += c0[0] * c0[2]; tot[2] += c1[2]
d = (tot[0] - tot[1]) / tot[2]
verdict("H20", d >= TH["h20"], f"price: easy kinds and rules in the language on {' and '.join(T2)}, last quarter, INV minus FULL {d:+.3f} over {tot[2]} sequences (needed at least {TH['h20']:+})")
held = sum(1 for _, ok in V if ok); failed = sum(1 for _, ok in V if ok is False); nov = sum(1 for _, ok in V if ok is None)
print(f"\n{held} held, {failed} failed, {nov} without a verdict, of {len(V)}")

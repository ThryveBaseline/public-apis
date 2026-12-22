"""ARC-14: the blind test by origin of the rules. NOT registered: written after the blind authors' rules had been
read and hashed (blind3/AUTHORS.md) and before any outcome of the registered run was seen. No frozen file is
changed and no threshold is new: the thresholds are score14.py's.

One outside author asked to be left out of the primary blind cohort. The registration takes every reply, so the
registered verdicts are over all authors. This script gives the per-rule expectations of the blind test
(H9 to H14 and H18) again for two groups, from the same run: authors 1 to 4 (this lab's fresh instances) and
authors 5 onward (authors from other labs). The whole-stream expectations (H15, H16) cannot be separated without
another run and are not given. "Held" and "failed" below are descriptions, not registered verdicts.

python3 -s origin14.py <analysis14.json>"""
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1])); ST = R["streams"]; C = R["meta"]["classes"]; B = "BLIND3"; K = ("0", "1", "2"); OWN = 4
TH = {"h9": 3, "h10": 0.60, "h11": 0.25, "h11_g": 0.22, "h12_lo": -0.04, "h12_hi": 0.06, "h13_lo": -0.03, "h13_hi": 0.20, "h14_gain": 0.15, "h14": 0.80, "h18": 0.70}


def tv(n, mn):
    c = ST[B]["tools"].get(n, {}).get(mn); return c[0] if c else float("nan")


def sm(n, mn):
    return float(np.mean([ST[B]["seeds"][k][n][mn][0] for k in K]))


def gain(k):
    return tv("INV", f"kind/{k}/last") - tv("FULL", f"kind/{k}/last")


def gain_g(k):
    return sm("G14", f"kind/{k}/last") - sm("G13", f"kind/{k}/last")


def say(h, ok, text):
    print(f"   {h:>4}  {'nothing to judge' if ok is None else ('held' if ok else 'failed'):<17}{text}")


allr = [k for k in ST[B]["kinds"] if k in C]; who = {k: int(k[1:k.index("_")][:-1]) for k in allr}; right = ST[B]["first_right_term_at"]
for name, ks in (("authors 1 to 4 (this lab's fresh instances)", [k for k in allr if who[k] <= OWN]), ("authors 5 onward (other labs)", [k for k in allr if who[k] > OWN]), ("all authors (as registered)", allr)):
    cl = lambda c: [k for k in ks if C[k]["class"] == c]  # noqa: E731
    sh, be, sp, la = cl("shared"), cl("beyond"), cl("split"), cl("language")
    shn = [k for k in sh if not C[k]["tabular"]]; ben = [k for k in be if not C[k]["tabular"]]; lan = [k for k in la if not C[k]["tabular"]]
    print(f"\n{name}: {len(ks)} rules kept; language {len(la)}, shared {len(sh)} (tabular {len(sh) - len(shn)}), split {len(sp)}, mixed {len(cl('mixed'))}, beyond {len(be)} (tabular {len(be) - len(ben)})")
    for k in ks:
        print(f"      {k:<30} {C[k]['class']:<9}{'tabular ' if C[k]['tabular'] else '        '} FULL {tv('FULL', f'kind/{k}/last'):.3f} INV {tv('INV', f'kind/{k}/last'):.3f} ORC {tv('ORC', f'kind/{k}/last'):.3f}"
              f"  INV minus FULL {gain(k):+.3f}  G14 minus G13 {gain_g(k):+.3f}" + (f"  right term at {right[k]}" if k in right else ""))
    say("H9", len(sh) >= TH["h9"], f"rules of class shared: {len(sh)} (threshold {TH['h9']}, set for all authors together)")
    got = [k for k in shn if k in right]
    say("H10", (len(got) >= TH["h10"] * len(shn)) if shn else None, f"shared and not tabular, right term adopted: {len(got)} of {len(shn)}")
    if shn:
        g, gg = float(np.mean([gain(k) for k in shn])), float(np.mean([gain_g(k) for k in shn]))
        say("H11", g >= TH["h11"] and gg >= TH["h11_g"], f"their mean gain {g:+.3f}, through the network {gg:+.3f}")
    else:
        say("H11", None, "no rule of class shared that is not tabular")
    g = float(np.mean([gain(k) for k in ben])) if ben else float("nan")
    say("H12", (TH["h12_lo"] <= g <= TH["h12_hi"]) if ben else None, f"beyond and not tabular ({len(ben)}): mean gain {g:+.3f}")
    g = float(np.mean([gain(k) for k in sp])) if sp else float("nan")
    say("H13", (TH["h13_lo"] <= g <= TH["h13_hi"]) if sp else None, f"split ({len(sp)}): mean gain {g:+.3f}")
    pool = [(k, True) for k in shn] + [(k, False) for k in ben + lan]; agree = [k for k, want in pool if (gain(k) >= TH["h14_gain"]) == want]
    say("H14", (len(agree) >= TH["h14"] * len(pool)) if pool else None, f"class predicts the outcome: {len(agree)} of {len(pool)}; not as predicted: {[k for k, _ in pool if k not in agree]}")
    a = [t for t in ST[B]["adopted"]["INV"] if (not t["right"]) or any(r in ks for r in t["rules"])]; mine = [t for t in a if t["right"]]
    print(f"         adopted terms that are a direction of one of these rules: {len(mine)}: {[t['term'] for t in mine]}")
a = ST[B]["adopted"]["INV"]; wrong = [t["term"] for t in a if not t["right"]]
print(f"\nBLIND3, all adopted terms: {len(a)}; right {len(a) - len(wrong)}; not a direction of any rule in the stream: {wrong} (an adopted term that is not right belongs to no group)")

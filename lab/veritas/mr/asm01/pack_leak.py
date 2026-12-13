"""What a pack of units of one program gives away, measured on the toy pool. Tooling. DRAFT.

    pack_leak.py run <spec.py> <parts.py> <pool.json> <out.json> [packs=2000] [seed=20261226]

Every unit is the reference in its normal form with one change, or two. The design shows a reader the
contract and the units, and not the reference. But a pack holds several units of one program, and
anyone may compare them. This script does the comparing mechanically, with no model and no table.

For a pack of k units drawn by seed from the pool:
  the text   For each distinct line, the middle of its counts over the k units (the lower middle when k
             is even). "Recovered" means these counts are exactly the reference's lines, order aside.
  the place  A line of a unit is odd if fewer than half of the other units have it; a line is absent
             from a unit if more than half of the others have it and the unit does not. "Located"
             means the odd lines are exactly the unit's lines that the reference lacks, and the absent
             lines exactly the reference's lines that the unit lacks.
  the oracle At each input, the output that most units of the pack give (ties: no output). "Right"
             means it equals the table. A harmful unit is "convictable by the odd one out" if on some
             input it differs from the pack's output and the pack's output is right: a reader with a
             tool could convict it by running the pack's units against each other, with no table and
             no understanding. Its chance in b draws from the domain is exact, as for D1.

Written before any run (S follows from the definitions, P is a prediction):
  L1 S  with k = 2 the text is never recovered: where the two units differ, neither line has a majority.
  L2 P  with k = 9 or more the text is recovered in at least 90% of packs.
  L3 P  with k = 3 or more the change is located exactly for at least 70% of units.
  L4 P  with k = 9 the pack's output is right on at least 95% of inputs, averaged over packs.
  L5 P  with k = 9 at least 95% of harmful units are convictable by the odd one out.
  L6 S  the odd one out never convicts a harmless unit by an input where the pack's output is right.
The toy has 15 lines and its pool is mostly wide units, both of which make comparison harder than it would
be for a longer program read mostly through hard units: fewer lines mean more units changing the same
line, and wide units are wrong together more often. So the toy's figures are not the benchmark's.
"""
import json
import os
import random
import sys
from collections import Counter
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import instruments as I  # noqa: E402

SIZES = (2, 3, 4, 6, 9, 12, 18)
BUDGETS = (3, 36, 360)


def lines_of(text):
    return Counter(ln for ln in text.split("\n") if ln.strip())


def run(spec_path, parts_path, pool_path, out_path, packs=2000, seed=20261226):
    L = I.load(spec_path, parts_path, pool_path)
    n, truth = L["n"], L["truth"]
    src = {u["id"]: u["source"] for u in json.load(open(pool_path, encoding="utf-8"))}
    ref = lines_of(L["normal"])
    units = L["units"]
    for u in units:
        u["text"] = lines_of(src[u["id"]])
        u["extra"], u["lacking"] = u["text"] - ref, ref - u["text"]
    rng = random.Random(seed)
    res = {}
    for k in SIZES:
        recovered = located = seen = right = harmful = odd_out = false_odd = 0
        chance = {b: Fraction(0) for b in BUDGETS}
        for _ in range(packs):
            pack = rng.sample(units, k)
            keys = set().union(*(u["text"] for u in pack))
            middle = Counter({ln: sorted(u["text"][ln] for u in pack)[(k - 1) // 2] for ln in keys})
            recovered += +middle == ref
            for u in pack:
                others = [v for v in pack if v is not u]
                have = lambda ln, c: sum(1 for v in others if v["text"][ln] >= c)  # noqa: E731
                odd = Counter({ln: sum(1 for c in range(1, cnt + 1) if 2 * have(ln, c) < len(others)) for ln, cnt in u["text"].items()})
                absent = Counter()
                for ln in keys:
                    top = max(v["text"][ln] for v in others)
                    absent[ln] = sum(1 for c in range(u["text"][ln] + 1, top + 1) if 2 * have(ln, c) > len(others))
                located += (+odd == u["extra"]) and (+absent == u["lacking"])
                seen += 1
            # the oracle
            voice = []
            for j in range(n):
                c = Counter(u["out"][j] for u in pack).most_common(2)
                voice.append(c[0][0] if len(c) == 1 or c[0][1] > c[1][1] else None)
            ok = [voice[j] == truth[j] for j in range(n)]
            right += sum(ok)
            for u in pack:
                w = sum(1 for j in range(n) if ok[j] and u["out"][j] != voice[j])
                if u["stratum"] == "E":
                    false_odd += w > 0
                else:
                    harmful += 1
                    odd_out += w > 0
                    for b in BUDGETS:
                        chance[b] += 1 - I.miss(n, w, b)
        res[str(k)] = dict(
            packs=packs, text_recovered=recovered / packs, change_located=located / seen,
            pack_output_right_share_of_inputs=right / (packs * n),
            harmful_units_convictable_by_the_odd_one_out=odd_out / harmful,
            mean_chance_of_that_conviction={str(b): round(float(chance[b] / harmful), 6) for b in BUDGETS},
            harmless_units_it_would_convict_where_the_pack_is_right=false_odd)
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in res[str(k)].items()})
    d1 = {str(b): round(float(sum(1 - I.miss(n, len(u["W"]), b) for u in units if u["stratum"] != "E")
                              / sum(1 for u in units if u["stratum"] != "E")), 6) for b in BUDGETS}
    expect = {
        "L1 S with two units the text is never recovered": res["2"]["text_recovered"] == 0,
        "L2 P with nine or more the text is recovered in at least 90% of packs": all(res[str(k)]["text_recovered"] >= 0.9 for k in SIZES if k >= 9),
        "L3 P with three or more the change is located for at least 70% of units": all(res[str(k)]["change_located"] >= 0.7 for k in SIZES if k >= 3),
        "L4 P with nine the pack's output is right on at least 95% of inputs": res["9"]["pack_output_right_share_of_inputs"] >= 0.95,
        "L5 P with nine at least 95% of harmful units are convictable by the odd one out": res["9"]["harmful_units_convictable_by_the_odd_one_out"] >= 0.95,
        "L6 S the odd one out convicts no harmless unit where the pack is right": all(r["harmless_units_it_would_convict_where_the_pack_is_right"] == 0 for r in res.values()),
    }
    out = dict(program=L["spec"].NAME, inputs=n, units=len(units), lines_of_the_reference=sum(ref.values()), seed=seed,
               by_pack_size=res, D1_with_the_table_on_harmful_units=d1, expectations=expect)
    json.dump(out, open(out_path, "w"), indent=1)
    for a, b in expect.items():
        print(("held   " if b else "FAILED ") + a)


if __name__ == "__main__":
    a = sys.argv[2:]
    kw = {k: int(v) for k, v in (x.split("=") for x in a[4:])}
    run(*a[:4], **kw)

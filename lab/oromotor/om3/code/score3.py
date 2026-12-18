"""ORO-MOTOR-03: grade the three arms with the strict and the lenient key (EXPECT03.md).

    python3 score3.py <cases.json> <summary.jsonl>

Rule (ORO-MOTOR-02's): SELECT exact; ABSTAIN with exactly the key's set; NONE cases accept
NONE or ABSTAIN. A wrong SELECT is any SELECT that is not correct under the strict key.
"""
import json
import sys
from collections import defaultdict


def correct(verdict, alts, exp):
    kind, target = exp
    if kind == "SELECT":
        return verdict == target
    if kind == "ABSTAIN":
        return verdict == "ABSTAIN" and set(a for a in (alts or "").split("|") if a) == set(target.split("|"))
    if kind == "NONE":
        return verdict in ("NONE", "ABSTAIN")
    return False


def main(casesf, summf):
    cases = {c["case"]: c for c in json.load(open(casesf))}
    rows = [json.loads(l) for l in open(summf)]
    tot = defaultdict(lambda: defaultdict(int))
    cost = defaultdict(list)
    t7 = defaultdict(int)
    print("case\ttpl\trep\tstrict key\tlenient key\tv2\tv1\trival   (strict/lenient)")
    for r in sorted(rows, key=lambda x: (x["rep"], int(x["case"][1:]))):
        c = cases[r["case"]]
        cells = []
        for arm in ("v2", "v1", "rival"):
            a = r[arm]
            s = correct(a["verdict"], a["alternatives"], c["correct"])
            l = s or correct(a["verdict"], a["alternatives"], c["lenient"])
            tot[arm]["strict"] += s; tot[arm]["lenient"] += l; tot[arm]["n"] += 1
            if a["verdict"] not in ("ABSTAIN", "NONE") and not s:
                tot[arm]["wrong_select"] += 1
            if a["verdict"] == "ABSTAIN" and c["correct"][0] == "SELECT":
                tot[arm]["abstain_on_select_key"] += 1
            if c["template"] == "T7":
                t7[arm] += s
            cost[arm].append(a["cost"])
            cells.append("%s %s (%d/%d)" % (a["verdict"], a["alternatives"] or "", s, l))
        print("%s\t%s\t%d\t%s\t%s\t%s" % (r["case"], c["template"], r["rep"], " ".join(c["correct"]),
                                          " ".join(c["lenient"]), "\t".join(cells)))
    print()
    print("arm\tstrict\tlenient\twrong SELECT\tABSTAIN where key is SELECT\tT7 strict\tmean cost")
    for arm in ("v2", "v1", "rival"):
        t = tot[arm]
        print("%s\t%d/%d\t%d/%d\t%d\t%d\t%d\t%.3f" % (arm, t["strict"], t["n"], t["lenient"], t["n"], t["wrong_select"],
                                                   t["abstain_on_select_key"], t7[arm], sum(cost[arm]) / len(cost[arm])))


if __name__ == "__main__":
    main(*sys.argv[1:3])

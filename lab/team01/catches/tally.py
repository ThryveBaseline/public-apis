"""Tally of the coded correction record.

usage: tally.py coded_rows.json

coded_rows.json holds, for each of two independent coders, one row per
conceded defect: block id, position within the block, and five codes
(see CODEBOOK.md). Free-text descriptions are not included.
"""
import collections
import json
import sys

FIELDS = ("finder", "how", "class", "kind", "consequence")
# Blocks that restate corrections recorded in another block of the same
# record (a summary page, and a design log that mirrors three round
# reports). Chosen after the coders reported the repetition.
MIRRORS = ("B12", "B13", "B14", "B15", "B20", "B21", "B22")


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs)
    cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else None


def share(rows, field, values):
    return round(sum(r[field] in values for r in rows) / len(rows), 3) if rows else None


def table(rows, field):
    c = collections.Counter(r[field] for r in rows)
    return {k: v for k, v in sorted(c.items(), key=lambda kv: -kv[1])}


def main():
    d = json.load(open(sys.argv[1]))
    out = {"blocks": d["blocks"], "mirror_blocks": list(MIRRORS)}
    coders = sorted(d["coders"])
    by = {c: collections.defaultdict(list) for c in coders}
    for c in coders:
        for r in d["coders"][c]:
            by[c][r["block"]].append(r)
    a, b = coders
    equal = [k for k in by[a] if len(by[a][k]) == len(by[b].get(k, []))]
    pairs = [(x, y) for k in equal for x, y in zip(by[a][k], by[b][k])]
    out["agreement"] = {
        "blocks_with_equal_counts": len(equal),
        "blocks": len(set(by[a]) | set(by[b])),
        "matched_defects": len(pairs),
        "kappa": {f: kappa([(x[f], y[f]) for x, y in pairs]) for f in FIELDS},
        "raw_agreement": {f: round(sum(x[f] == y[f] for x, y in pairs) / len(pairs), 3) for f in FIELDS},
    }
    for frame in ("all_blocks", "without_mirror_blocks"):
        res = {}
        for c in coders:
            rows = [r for r in d["coders"][c] if frame == "all_blocks" or r["block"] not in MIRRORS]
            other = [r for r in rows if r["finder"] == "OTHER_LAB"]
            res[c] = {
                "defects": len(rows),
                "tables": {f: table(rows, f) for f in FIELDS},
                "X1_other_lab_share": share(rows, "finder", {"OTHER_LAB"}),
                "X2_self_share": share(rows, "finder", {"SELF"}),
                "X3_other_lab_finds": len(other),
                "X3_arith_defn_overclaim": share(other, "class", {"ARITH", "DEFN", "OVERCLAIM"}),
                "X3_control_validity_assumption": share(other, "class", {"CONTROL", "VALIDITY", "ASSUMPTION"}),
                "X4_omission_share": share(rows, "kind", {"OMISSION"}),
                "X6_headline_share": share(rows, "consequence", {"HEADLINE"}),
                "other_lab_class": table(other, "class"),
                "other_lab_kind": table(other, "kind"),
                "other_lab_how": table(other, "how"),
                "other_lab_consequence": table(other, "consequence"),
                "other_lab_class_by_kind": {
                    k: table([r for r in other if r["kind"] == k], "class") for k in ("ASSERTION", "OMISSION")
                },
                "other_lab_consequence_by_class": {
                    k: table([r for r in other if r["class"] == k], "consequence")
                    for k in sorted({r["class"] for r in other})
                },
            }
        out[frame] = res
    # defects on which both coders agree on finder and class (matched rows, mirrors removed)
    both = [(x, y) for x, y in pairs if x["block"] not in MIRRORS]
    agree = [x for x, y in both if x["finder"] == y["finder"] == "OTHER_LAB" and x["class"] == y["class"]]
    out["both_coders_agree_other_lab_and_class"] = {"matched_without_mirrors": len(both), "agreeing": len(agree), "class": table(agree, "class")}
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


if __name__ == "__main__":
    main()

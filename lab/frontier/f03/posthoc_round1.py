#!/usr/bin/env python3
"""F-03 round 1, POST-HOC pass. Written after F03-round1.json was inspected.

Nothing here changes the frozen result; it explains it. Two questions:

1. Mining (P7). The frozen rule credits an ambiguity when readers disagree on
   an input on which exactly that ambiguity flips the reference. It does not
   require the readers' split to follow that ambiguity. This pass prints, for
   every disagreement input, the 12-reader verdict pattern, and for the
   attributed inputs whether the split is explained by the planted ambiguity
   (it can only be if readers differ in their reading of it).

2. Probe 4.4-uncal-all-q0. Contract 4.4 says "every reading must have a q
   member, and its value must be 0". A reading also has a member named
   `value`, so "its value" has two referents. This pass re-scores P1, P2 and
   P6 with that probe moved from "definite" to an unplanted ambiguity U1.
   The reclassification is a judgement call and is labelled so in F-03.

    python3 -I lab/frontier/f03/posthoc_round1.py <sealed_dir> <readers_dir> F03-round1.json

Reads the verdict files analyze_f03.py wrote (_probe_verdicts.txt,
_mining_verdicts.txt); executes only the reference (ceiling below).
"""
import base64
import collections
import itertools
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "standards"))
from integrity import Budget  # noqa: E402

AMB = ["A1", "A2", "A3", "A4", "A5", "A6"]
TIERS = ["haiku", "sonnet", "opus"]
U1_PROBE = "4.4-uncal-all-q0"


def main():
    sealed, rdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sys.path.insert(0, str(sealed))
    import mtr_ref  # noqa: E402

    budget = Budget("reference_executions", 200000)
    probes = [json.loads(l) for l in open(sealed / "probes.jsonl")]
    mining = [base64.b64decode(json.loads(l)["b64"]) for l in open(sealed / "mining.jsonl")]
    readers = sorted(p.name for p in rdir.iterdir() if p.is_dir())
    readers = [r for t in TIERS for r in readers if r.startswith(t)]
    pv = {r: (rdir / r / "_probe_verdicts.txt").read_text().strip() for r in readers}
    mv = {r: (rdir / r / "_mining_verdicts.txt").read_text().strip() for r in readers}
    assert all(len(pv[r]) == len(probes) and len(mv[r]) == len(mining) for r in readers)
    acc = lambda c: c == "A"  # X/N/T count as reject, as in the frozen analysis

    # 1. Mining patterns.
    res = budget.reserve(len(mining) * 7)
    assert res is not None, "ceiling would be crossed; refusing to start"
    def run_ref(x, read=None):
        res.consume()
        return mtr_ref.accepts(x, read)
    ref = [run_ref(x) for x in mining]
    active = [tuple(a for a in AMB if run_ref(x, {a: "B"}) != ref[j]) for j, x in enumerate(mining)]
    res.close()
    dis = [j for j in range(len(mining)) if len({acc(mv[r][j]) for r in readers}) > 1]
    pat = lambda j: "".join("A" if acc(mv[r][j]) else "R" for r in readers)
    all_patterns = collections.Counter(pat(j) for j in dis)
    attributed = [j for j in dis if len(active[j]) == 1]
    attr_patterns = collections.Counter((active[j][0], pat(j)) for j in attributed)
    # A planted ambiguity can explain a split only if readers differ in their reading of it.
    readings = json.load(open(sys.argv[3]))["per_reader"] if len(sys.argv) > 3 else None
    explained = None
    if readings:
        explained = 0
        for j in attributed:
            a = active[j][0]
            if len({readings[r]["readings"][a] for r in readers}) > 1:
                explained += 1

    # 2. Re-score with U1 moved out of "definite".
    def tier_stats(definite_ids):
        out = {}
        for t in TIERS:
            rs = [r for r in readers if r.startswith(t)]
            errs = [sum(1 for i in definite_ids if acc(pv[r][i]) != probes[i]["expected_A"]) for r in rs]
            cells_all = cells_wit = 0
            for a, b in itertools.combinations(rs, 2):
                for i, p in enumerate(probes):
                    if p["kind"] == "multi" or (p["kind"] == "definite" and i not in definite_ids):
                        continue  # as frozen: witness + definite cells only
                    if acc(pv[a][i]) != acc(pv[b][i]):
                        cells_all += 1
                        cells_wit += p["kind"] == "witness"
            out[t] = {"mean_definite_errors": sum(errs) / len(rs),
                      "disagreeing_cells_all": cells_all, "disagreeing_cells_witness": cells_wit,
                      "purity": (cells_wit / cells_all) if cells_all else "VOID"}
        return out

    definite_all = [i for i, p in enumerate(probes) if p["kind"] == "definite"]
    u1 = [i for i in definite_all if probes[i]["rule"] == U1_PROBE]
    definite_wo_u1 = [i for i in definite_all if i not in u1]
    u1_split = {r: pv[r][u1[0]] for r in readers} if u1 else {}

    print(json.dumps({
        "status": "F-03 round 1 POST-HOC (written after results were inspected)",
        "budget": budget.receipt(),
        "mining": {
            "disagreement_inputs": len(dis),
            "distinct_patterns": len(all_patterns),
            "patterns_reader_order": readers,
            "patterns": all_patterns.most_common(),
            "attributed_inputs": len(attributed),
            "attributed_by_ambiguity_and_pattern": [[a, p, n] for (a, p), n in attr_patterns.most_common()],
            "attributed_splits_explained_by_the_ambiguity": explained,
        },
        "U1_probe": {"rule": U1_PROBE, "verdicts": u1_split, "expected_frozen": probes[u1[0]]["expected_A"] if u1 else None},
        "rescored_with_U1_as_ambiguity": tier_stats(definite_wo_u1),
        "frozen_definition_for_comparison": tier_stats(definite_all),
    }, indent=1))


if __name__ == "__main__":
    main()

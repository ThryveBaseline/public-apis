#!/usr/bin/env python3
"""ASM-01: the range left open by missing reads, on two bases whose value lies ABOVE the margin. POST HOC.

    envelope_more.py [reps=500] [B=1000] [seed=20270104] [jobs=4]      Output: envelope_more_F4.json

Written after envelope.py was run and read. Its three bases all have a value below the margin, so the only
wrong claim open to the module there was a wrong "supported", and it made none in 3,849 claims: the prediction
that reads missing on a participant's misses would make it wrong (N7) failed. That leaves the other direction
untried: a value above the margin and a wrong "refuted". This runs envelope.world, unchanged, on the two bases
above the margin, with reads missing unit by unit at 0.02 and on a participant's misses at 0.10 and 0.30.

Written before this was run (2026-12-14):
  F1 S  wherever the two-program method is used its fillings attain its range, and the complete table's
        statistic lies inside the range in every sample.
  F2 P  the module's rule is wrong about the value with nothing missing in fewer than 5% of samples in each
        of the six worlds. (N7 predicted harm and failed; this predicts none.)
  F3 P  on its misses at 0.30 the statistic is undefined in more than half of the samples on both bases.
  F4 P  unit by unit at 0.02 the side of the margin is settled in 50% to 90% of samples on the 45% base and
        in at least 90% on the 70% base.
"""
import json
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envelope  # noqa: E402


def main(a):
    reps = int(a[0]) if a else 500
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20270104
    jobs = int(a[3]) if len(a) > 3 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    V = json.load(open(os.path.join(here, "target_check_F4.json")))["value_with_no_loss"]
    bases = ("45% family-specific", "70% family-specific")
    todo = [(f"{b} | {k} | {r}", b, m, r) for b in bases for k, m, r in (("unit", "unit", 0.02), ("on its misses", "misses", 0.10), ("on its misses", "misses", 0.30))]
    todo = [(w, k, b, m, r, V[b], reps, B, seed) for w, (k, b, m, r) in enumerate(todo)]
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(envelope.world, todo)):
            out[key] = row
            print(key, json.dumps({k: row[k] for k in ("share_of_reads_missing", "mean_width", "undefined", "claims", "refuted", "supported",
                                                         "wrong_about_nothing_missing", "held", "opposite", "open", "side_settled", "two_program_method_used")}), flush=True)
    expected = {
        "F1 S fillings attain the range wherever the two-program method is used, and the complete table lies inside in every sample":
            bool(all(r["fillings_attain_range"] == r["two_program_method_used"] and r["complete_inside_range"] == reps for r in out.values())),
        "F2 P wrong about the value with nothing missing in fewer than 5% of samples in every world":
            bool(all(r["wrong_about_nothing_missing"] < 0.05 * reps for r in out.values())),
        "F3 P on its misses at 0.30: undefined in more than half of samples on both bases":
            bool(all(out[f"{b} | on its misses | 0.3"]["undefined"] > 0.5 * reps for b in bases)),
        "F4 P unit by unit at 0.02: side settled in 50% to 90% of samples on the 45% base and at least 90% on the 70% base":
            bool(0.5 * reps <= out[f"{bases[0]} | unit | 0.02"]["side_settled"] <= 0.9 * reps and out[f"{bases[1]} | unit | 0.02"]["side_settled"] >= 0.9 * reps),
    }
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(reps=reps, B=B, seed=seed, expectations_written_before_this_run=expected, results=out), open(os.path.join(here, "envelope_more_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])

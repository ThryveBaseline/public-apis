#!/usr/bin/env python3
"""ASM-01: the one-unit chain on the toy over many seeds. POST HOC: written after one_unit_chain.py was run once.

    one_unit_chain_seeds.py <spec.py> <parts.py> <pool.json> <contract.md> <out.json> [seeds=300] [R=2000] [B=300] [jobs=3]

Why. On its one registered seed the chain's test from the seeded order flagged participant A, which was made
with no loss of any kind, as well as D, which was made with one (K8 failed). One run cannot say whether that
was the chance the level allows or a fault in the test. This repeats the whole chain, from the sample to the
claims, on seeds 1 to `seeds`, and counts. Nothing but the seed changes, and no file of the chain is changed.

Written before this was run (2026-12-14), after seeing the one registered run and one development run:
  Q1 S  the randomisation p-value is valid whatever the sample, so each of A, B and C is flagged by the
        "answered places" test in at most 0.05 / 4 of seeds, up to the error of counting: at most 9 of 300.
  Q2 P  at least one of A, B, C is flagged in at most 6% of seeds.
  Q3 P  D is flagged by the "answered places" test in at least 50% of seeds, and in fewer than 90%: a test on
        64 reads to a pass cannot be relied on to see one stretch lost in each pass.
  Q4 P  C is flagged by the "all places" test in fewer than 25% of seeds.
  If Q1 fails the test is wrong and is withdrawn from the candidate until the fault is found.
"""
import json
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one_unit_chain as oc  # noqa: E402
import reader_chain as rc  # noqa: E402

_L = {}


def one(job):
    seed, paths, R, B = job
    if "L" not in _L:
        _L["L"] = rc.load(*paths[:3])
        _L["contract"] = open(paths[3], encoding="utf-8").read()
    L = _L["L"]
    harmful, harmless, half = oc.draw_sample(L["units"], seed)
    order, record = oc.run_calls(L, _L["contract"], harmful + harmless, seed)
    out, _ = oc.analyse(L, order, record, harmful, half, seed, R, B)
    c = out["claims"]
    return dict(seed=seed, answered=out["flagged_answered_places"], all=out["flagged_all_places"], calls=len(record),
                verdict={k: c[k]["module_verdict"] for k in c}, side={k: c[k]["side_of_the_margin"] for k in c},
                width={k: round(c[k]["range"][1] - c[k]["range"][0], 6) for k in c}, conclusion={k: c[k]["conclusion"] for k in c})


def main(a):
    paths, out_path = a[:4], a[4]
    seeds = int(a[5]) if len(a) > 5 else 300
    R = int(a[6]) if len(a) > 6 else 2000
    B = int(a[7]) if len(a) > 7 else 300
    jobs = int(a[8]) if len(a) > 8 else 3
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        rows = sorted(pool.imap_unordered(one, [(s, paths, R, B) for s in range(1, seeds + 1)], chunksize=4), key=lambda r: r["seed"])
    n = len(rows)
    cnt = lambda f: sum(1 for r in rows if f(r))
    tot = dict(seeds=n,
               flagged_answered={x: cnt(lambda r, x=x: x in r["answered"]) for x in oc.NAMES},
               flagged_all={x: cnt(lambda r, x=x: x in r["all"]) for x in oc.NAMES},
               any_of_A_B_C_flagged_answered=cnt(lambda r: any(x in r["answered"] for x in "ABC")),
               D_alone_flagged_answered=cnt(lambda r: r["answered"] == ["D"]),
               verdict_with_retries={v: cnt(lambda r, v=v: r["verdict"]["with_retries"] == v) for v in ("supported", "refuted", "unresolved", "undefined")},
               side_settled_with_retries=cnt(lambda r: r["side"]["with_retries"] != "not settled"),
               side_settled_first_only=cnt(lambda r: r["side"]["first_only"] != "not settled"),
               narrower_with_retries=cnt(lambda r: r["width"]["with_retries"] < r["width"]["first_only"]),
               mean_width_with_retries=round(sum(r["width"]["with_retries"] for r in rows) / n, 5),
               mean_width_first_only=round(sum(r["width"]["first_only"] for r in rows) / n, 5),
               claims_with_retries=cnt(lambda r: r["verdict"]["with_retries"] in ("supported", "refuted")),
               claims_held_with_retries=cnt(lambda r: r["verdict"]["with_retries"] in ("supported", "refuted") and r["conclusion"]["with_retries"] == "held"),
               mean_charged_calls=round(sum(r["calls"] for r in rows) / n, 1))
    fa = tot["flagged_answered"]
    expected = {
        "Q1 S each of A, B, C flagged (answered places) in at most 9 of 300 seeds": bool(max(fa["A"], fa["B"], fa["C"]) <= 9 * n / 300),
        "Q2 P at least one of A, B, C flagged in at most 6% of seeds": bool(tot["any_of_A_B_C_flagged_answered"] <= 0.06 * n),
        "Q3 P D flagged in at least 50% and fewer than 90% of seeds": bool(0.5 * n <= fa["D"] < 0.9 * n),
        "Q4 P C flagged by the all-places test in fewer than 25% of seeds": bool(tot["flagged_all"]["C"] < 0.25 * n),
    }
    json.dump(dict(R=R, B=B, totals=tot, expectations_written_before_this_run=expected, rows=rows), open(out_path, "w"), indent=1)
    print(json.dumps(tot, indent=1))
    print("expectations:", json.dumps(expected, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 6:
        sys.exit(__doc__)
    main(sys.argv[1:])

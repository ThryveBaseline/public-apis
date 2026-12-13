#!/usr/bin/env python3
"""ASM-01 design check: the headline rule with registered shares, on the layout decided in section 26.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft; this is not the run of step 6 of stage 0, which is
made on the frozen script.

Why this exists. Section 26 gave as a reason for keeping the interval from
resampled packs that the error rates of the headline rule had been measured.
The other lab pointed out that those runs did not use the path with
registered shares, and section 28 withdrew the reason. This script measures
that path, on the layout section 26 decided: 84 units, two programs, one
sample every participant reads (no core and no extension), four packs to a
program of 10 and 11 units, ties by the mean rule, margin 0.05.

One thing follows from the module's text and needs no run. The headline is
the unit rule's verdict where every check agrees with it, and "unresolved"
otherwise. Whichever interval is taken from resampled packs, it can only
withhold a verdict. So in any one sample the headline claims nothing the
unit rule does not claim, and its rate of wrong claims cannot exceed the
unit rule's. The unit rule resamples units within strata of fixed size and
never used the changed path. What registered shares can change is how often
a verdict is withheld. The script asserts the first statement in every run
and measures the second.

Usage
  registered_sim.py run [F=4] [reps=1000] [B=1000] [BL=300] [seed=20261221] [jobs=4]
        the thirty worlds of rule_sim2.py. Each sample goes through
        analysis.decide() once, with registered_shares=True, which gives the
        headline as coded and the headline with registered shares from the
        same resamples. Output: registered_sim_F{F}.json

Expected, written before the run of 2026-12-13.
  1. In no run does either headline claim what the unit rule does not
     (asserted; a failure stops the run).
  2. The two headlines differ in fewer than one run in a hundred, in every
     world: packs differ by one unit, so a program's share moves by about a
     twentieth at most in a resample.
  3. The share of unit verdicts withheld with registered shares is within
     0.02 of the share withheld as coded, in every world.
  4. The unit rule on this layout behaves as it did on the layout with
     halves (section 9.3: worst wrong verdict 0.013, worst wrong claim about
     the sign 0.113, 400 runs a cell): wrong verdict at most 0.02 and wrong
     sign at most 0.13 in every world.

Added after the first run, and before the second. The first run (four
participants, seed 20261221) had the four expectations above. The script
then gained a count of which check withholds a verdict, and nothing else:
the same seeds give the same samples and the same resamples, and every
figure of the first run is required to come out again. The other lab had
called this lab's reading, that leaving a pack out supplies most of the
protection, unmeasured.
  5. Of the unit verdicts the headline withholds, the interval from
     resampled packs accounts for under a fifth by itself, in every world
     with no degraded calls. Where calls are degraded it widens, and no
     share is predicted there.
"""
import json
import multiprocessing
import sys

import numpy as np

import analysis
import rule_sim2 as old

N, P, K, DELTA = 84, 2, 11, 0.05
ZERO_BAND = 0.002          # as rule_sim3.py: a true value this close to zero is taken as zero
RULES = ("unit", "headline_as_coded", "headline_registered")


def world(job):
    w, bname, sname, F, reps, B, BL, seed = job
    sc = dict(old.BASE[bname], **old.SHOCKS[sname])
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    lead = analysis.LEVELS[0]
    truth = float(np.mean([analysis.H1(X, vendor, pg, "mean").scores().mean()
                           for X, pg, _ in (old.gen(rng, N, F, P, K, sc) for _ in range(3000))]))
    zero = abs(truth) < ZERO_BAND
    c = {}
    for k in RULES:
        c.update({f"supported_{k}": 0, f"refuted_{k}": 0, f"wrong_{k}": 0, f"above_{k}": 0, f"below_{k}": 0,
                  f"wrong_sign_{k}": 0})
    c.update(withheld_as_coded=0, withheld_registered=0, headlines_differ=0, headline_signs_differ=0,
             pack_verdicts_differ=0, unit_verdicts=0, resamples_undefined_registered=0, resamples_undefined_as_coded=0,
             withheld_by_a_pack_left_out_alone=0, withheld_by_the_pack_interval_alone=0, withheld_by_both=0)
    sizes = None
    for _ in range(reps):
        X, prog, pack = old.gen(rng, N, F, P, K, sc)
        if sizes is None:
            sizes = [[int((pack == g).sum()) for g in np.unique(pack[prog == p])] for p in np.unique(prog)]
        half = np.zeros(N, dtype=int)
        r = analysis.decide(analysis.H1(X, vendor, prog, "mean"), prog, half, pack, rng, DELTA, B=B, B_pack=B,
                            B_left_out=BL, registered_shares=True)
        reg = r["with_registered_shares"]["packs_within_program"]
        uv, us = r["unit_verdict"][lead], r["unit_sign"][lead]
        got = dict(unit=(uv, us), headline_as_coded=(r["headline"], r["headline_sign"]),
                   headline_registered=(reg["headline"], reg["headline_sign"]))
        for k in RULES[1:]:
            # a headline is the unit rule's claim or no claim
            assert got[k][0] in (0, uv) and got[k][1] in (0, us), (k, got)
        for k, (v, s) in got.items():
            c[f"supported_{k}"] += v == 1
            c[f"refuted_{k}"] += v == -1
            c[f"above_{k}"] += s == 1
            c[f"below_{k}"] += s == -1
            c[f"wrong_{k}"] += (v == 1 and truth < DELTA) or (v == -1 and truth > DELTA)
            c[f"wrong_sign_{k}"] += (s == 1 and (zero or truth < 0)) or (s == -1 and (zero or truth > 0))
        c["unit_verdicts"] += uv != 0
        c["withheld_as_coded"] += uv != 0 and r["headline"] == 0
        c["withheld_registered"] += uv != 0 and reg["headline"] == 0
        if uv != 0 and reg["headline"] == 0:
            left_out = bool(r["packs_left_out_that_change_the_verdict"])
            interval = reg["verdict"] != uv
            assert left_out or interval
            c["withheld_by_a_pack_left_out_alone"] += left_out and not interval
            c["withheld_by_the_pack_interval_alone"] += interval and not left_out
            c["withheld_by_both"] += left_out and interval
        c["headlines_differ"] += r["headline"] != reg["headline"]
        c["headline_signs_differ"] += r["headline_sign"] != reg["headline_sign"]
        c["pack_verdicts_differ"] += r["pack_resampled_verdict"] != reg["verdict"]
        c["resamples_undefined_registered"] += reg["undefined"]
        c["resamples_undefined_as_coded"] += r["pack_resamples_undefined"]
    row = {k: (int(v) if k.startswith("resamples_") else round(v / reps, 4)) for k, v in c.items()}
    return w, f"{bname} | {sname}", dict(true_value=round(truth, 4), true_value_taken_as_zero=bool(zero),
                                         pack_sizes=sizes, **row)


def run(a):
    F = int(a[0]) if a else 4
    reps = int(a[1]) if len(a) > 1 else 1000
    B = int(a[2]) if len(a) > 2 else 1000
    BL = int(a[3]) if len(a) > 3 else 300
    seed = int(a[4]) if len(a) > 4 else 20261221
    jobs = int(a[5]) if len(a) > 5 else 4
    todo = [(w, b, s, F, reps, B, BL, seed)
            for w, (b, s) in enumerate((b, s) for b in old.BASE for s in old.SHOCKS)]
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
    for key, row in out.items():
        print(f"{key:86s} T={row['true_value']:+.3f} | unit: sup {row['supported_unit']:.3f} ref {row['refuted_unit']:.3f} "
              f"wrong {row['wrong_unit']:.3f} wrong sign {row['wrong_sign_unit']:.3f} | withheld: coded "
              f"{row['withheld_as_coded']:.3f} registered {row['withheld_registered']:.3f} | headlines differ "
              f"{row['headlines_differ']:.4f} | withheld by a pack left out alone {row['withheld_by_a_pack_left_out_alone']:.3f} "
              f"interval alone {row['withheld_by_the_pack_interval_alone']:.3f} both {row['withheld_by_both']:.3f}", flush=True)
    worst = {k: max(r[k] for r in out.values()) for k in
             ("wrong_unit", "wrong_headline_as_coded", "wrong_headline_registered", "wrong_sign_unit",
              "wrong_sign_headline_as_coded", "wrong_sign_headline_registered", "headlines_differ",
              "headline_signs_differ", "pack_verdicts_differ")}
    worst["withheld_registered_minus_as_coded_largest_gap"] = round(
        max(abs(r["withheld_registered"] - r["withheld_as_coded"]) for r in out.values()), 4)
    calm = [r for k, r in out.items() if "calls" not in k and "call in" not in k]
    assert len(calm) == 18
    share = [r["withheld_by_the_pack_interval_alone"] / r["withheld_registered"] for r in calm if r["withheld_registered"] > 0]
    worst["pack_interval_alone_as_a_share_of_withheld_largest_with_no_degraded_calls"] = round(max(share), 4)
    expected = {
        "1 no headline claims what the unit rule does not (asserted in every run)": True,
        "2 the two headlines differ in under 1% of runs in every world": bool(worst["headlines_differ"] < 0.01),
        "3 withheld with registered shares within 0.02 of withheld as coded in every world":
            bool(worst["withheld_registered_minus_as_coded_largest_gap"] <= 0.02),
        "4 unit rule: wrong verdict at most 0.02 and wrong sign at most 0.13 in every world":
            bool(worst["wrong_unit"] <= 0.02 and worst["wrong_sign_unit"] <= 0.13),
        "5 the pack interval alone accounts for under a fifth of withheld verdicts where no calls are degraded":
            bool(max(share) < 0.2),
    }
    print("worst over the thirty worlds:", json.dumps(worst))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, P=P, K=K, n=N, delta=DELTA, reps=reps, B=B, BL=BL, seed=seed, ties="mean", halves="none",
                   worst_over_worlds=worst, expectations_written_before_the_run=expected, results=out),
              open(f"registered_sim_F{F}.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == "run":
        run(a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

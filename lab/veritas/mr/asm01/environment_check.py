#!/usr/bin/env python3
"""ASM-01 design check: a failure that spans the whole experiment, the other lab's boundary example, on the module.

SYNTHETIC. Two tables of reads, made by hand. No benchmark, no reader, no
result of any study. analysis.py is a draft and is not frozen.

The other lab gave this by reasoning only (2026-12-13), as the limit of what
any ordering of calls can do. Four participants from four vendors, in two
groups of two; two programs of 42 units; each unit's two reads alike. One
regime is drawn for the whole experiment:
  with probability 0.9  every participant convicts every unit;
  with probability 0.1  group A convicts only the units of program 0, and
                        group B only those of program 1.
Its claims: in the first regime every unit scores 0 for H1; in the second
every unit scores 2/3; so across experiments the expectation is 1/15, over
the margin of 0.05. But an experiment that lands in the first regime sees 84
scores of 0, the unit rule's upper end is 1 - 0.05^(1/84) = 0.035035, and it
refutes. The pack checks do not stop it either: with a pack of 11 left out,
73 scores of 0 still put the upper end under 0.05, and resampled packs give
nothing but 0.

This script builds the two tables and passes each through decide() on the
layout of section 26. Nothing is sampled except the resamples inside
decide().

    environment_check.py <out.json>

Written before the run (all follow from the definitions; the other lab's
reasoning is what is being checked):
  E1  regime one: every score is 0; the unit rule refutes, with upper end
      0.035035; no pack left out changes the verdict; the pack interval
      refutes; the headline is "refuted".
  E2  regime two: every score is 2/3; the unit rule supports; the headline
      is "supported".
  E3  the expectation over regimes is 1/15 exactly, so the headline of
      regime one is wrong about it, and that is nine experiments in ten.
"""
import json
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import rule_sim2 as old  # noqa: E402

N, P, K, DELTA = 84, 2, 11, 0.05


def main(out_path):
    prog, pack = old.layout(N, P, K)
    assert (prog == 0).sum() == (prog == 1).sum() == 42
    ones = np.ones(N)
    a, b = (prog == 0).astype(float), (prog == 1).astype(float)
    tables = {
        "one: everyone convicts everything": np.stack([np.stack([ones, ones])] * 4),
        "two: group A convicts program 0 only, group B program 1 only": np.stack([np.stack([a, a]), np.stack([a, a]), np.stack([b, b]), np.stack([b, b])]),
    }
    lead = analysis.LEVELS[0]
    out = {}
    for i, (name, X) in enumerate(tables.items()):
        stat = analysis.H1(X, [0, 1, 2, 3], prog, "mean")
        s = stat.scores()
        r = analysis.decide(stat, prog, np.zeros(N, dtype=int), pack, np.random.default_rng([20261229, i]), DELTA,
                            B=10000, B_pack=10000, B_left_out=10000, registered_shares=True)
        reg = r["with_registered_shares"]["packs_within_program"]
        out[name] = dict(scores=sorted({str(Fraction(float(x)).limit_denominator(1000)) for x in s}),
                         unit_interval=[round(x, 6) for x in r["interval"][lead]], unit_verdict=analysis.VERDICT[r["unit_verdict"][lead]],
                         packs_left_out_that_change_the_verdict=len(r["packs_left_out_that_change_the_verdict"]),
                         pack_interval=[round(x, 6) for x in reg["interval"]], pack_verdict=analysis.VERDICT[reg["verdict"]],
                         headline=analysis.VERDICT[reg["headline"]], exact_interval_used=bool(r["exact_interval_used"]))
        print(name, json.dumps(out[name]))
    one, two = out["one: everyone convicts everything"], out["two: group A convicts program 0 only, group B program 1 only"]
    target = Fraction(9, 10) * 0 + Fraction(1, 10) * Fraction(2, 3)
    expect = {
        "E1 regime one: scores all 0, upper end 0.035035, refuted, no pack changes it, pack interval refutes, headline refuted":
            one["scores"] == ["0"] and abs(one["unit_interval"][1] - (1 - 0.05 ** (1 / 84))) < 1e-6 and one["unit_verdict"] == "refuted"
            and one["packs_left_out_that_change_the_verdict"] == 0 and one["pack_verdict"] == "refuted" and one["headline"] == "refuted",
        "E2 regime two: scores all 2/3, supported, headline supported":
            two["scores"] == ["2/3"] and two["unit_verdict"] == "supported" and two["headline"] == "supported",
        "E3 the expectation over regimes is 1/15, over the margin": target == Fraction(1, 15) and float(target) > DELTA,
    }
    json.dump(dict(n=N, delta=DELTA, expectation_over_regimes=str(target), upper_end_with_84_zeros=round(1 - 0.05 ** (1 / 84), 6),
                   upper_end_with_73_zeros=round(1 - 0.05 ** (1 / 73), 6), results=out, expectations=expect), open(out_path, "w"), indent=1)
    print("expectations:", json.dumps(expect, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])

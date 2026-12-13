"""The exact target of the two-participant witness of veto_sim.py, by enumeration. Tooling. DRAFT.

    h1_target.py <out.json>

The world of the other lab's counter-example: each pack is all ones with probability q = 0.02 and all
zeros otherwise, independently, on the layout of two programs with packs of 11, 11, 10 and 10 units.
veto_sim.py gave it two ways: as a plain mean, and as a table of two participants' reads (one convicts
every unit outside the packs of ones, the other convicts those packs only). The plain mean of that world
has expectation q. The other lab pointed out that the H1 statistic of the table does not: when the packs
of ones outweigh the rest of a program, the second participant becomes the stronger member for the other
program and the scores there turn over. Its figure for the expectation is

    q + (1 - 2q)(3q^2 - 2q^3) = 0.02113664 at q = 0.02.

This script does not use that algebra. It builds the table for each of the 256 patterns of packs of ones,
takes the module's own H1 scores (ties "mean"), and sums them with exact weights.

Written before the run (S: follows from the definitions):
  T1 S  the plain mean's expectation is q exactly.
  T2 S  the H1 expectation is the other lab's figure exactly.
  T3 S  the two differ only through patterns where the ones are at least half of a program's units:
        on every other pattern the H1 scores are the plain numbers.
"""
import itertools
import json
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import rule_sim2 as old  # noqa: E402

N, P, K = 84, 2, 11
Q = Fraction(2, 100)


def main(out_path):
    prog, pack = old.layout(N, P, K)
    ids = [int(g) for g in np.unique(pack)]
    size = {g: int((pack == g).sum()) for g in ids}
    of = {g: int(prog[pack == g][0]) for g in ids}
    assert sorted(size[g] for g in ids if of[g] == 0) == [10, 10, 11, 11] == sorted(size[g] for g in ids if of[g] == 1)
    plain = h1 = Fraction(0)
    same = differ = 0
    explained = True
    for ones in itertools.product((0, 1), repeat=len(ids)):
        on = [g for g, o in zip(ids, ones) if o]
        w = Q ** len(on) * (1 - Q) ** (len(ids) - len(on))
        y = np.isin(pack, on).astype(float)
        X = np.stack([np.stack([1 - y, 1 - y]), np.stack([y, y])])
        s = analysis.H1(X, [0, 1], prog, "mean").scores()
        assert np.isin(s, (0.0, 0.5, 1.0)).all()
        plain += w * Fraction(int(y.sum()), N)
        h1 += w * Fraction(int(round(2 * s.sum())), 2 * N)
        heavy = any(2 * sum(size[g] for g in on if of[g] == p) >= sum(size[g] for g in ids if of[g] == p) for p in (0, 1))
        if np.array_equal(s, y):
            same += 1
            explained &= not heavy
        else:
            differ += 1
            explained &= heavy
    formula = Q + (1 - 2 * Q) * (3 * Q ** 2 - 2 * Q ** 3)
    expect = {
        "T1 S the plain mean's expectation is q exactly": plain == Q,
        "T2 S the H1 expectation is the other lab's figure exactly": h1 == formula,
        "T3 S the scores differ from the plain numbers exactly on patterns where ones are at least half of a program": explained,
    }
    out = dict(q=float(Q), patterns=2 ** len(ids), patterns_where_H1_scores_are_the_plain_numbers=same,
               patterns_where_they_differ=differ, expectation_of_the_plain_mean=str(plain),
               expectation_of_H1=str(h1), expectation_of_H1_decimal=float(h1), the_other_labs_formula=float(formula),
               expectations=expect)
    json.dump(out, open(out_path, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])

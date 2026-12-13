#!/usr/bin/env python3
"""ASM-01 design check: how wide is the interval from resampled packs when a
stratum holds only a few packs?

SYNTHETIC and EXACT parts, each labelled. No benchmark, no program under
test, no reader and no result of any study is used. The earlier scripts and
their outputs stay as they were.

Why this exists. Section 9.2 resamples whole packs as a check on the unit
rule, and both labs now hold that packs are resampled within program and
half, each stratum at its registered share. A stratum then holds as few as
two packs. A resample of G packs drawn with replacement from G understates
the variance of their mean by the factor (G - 1) / G: one half at two packs,
three quarters at four. This is the known few-clusters shortfall of the
plain bootstrap (survey sampling has rescaled bootstraps for it). The first
output of shares_check.py showed it: the pack interval was about 0.7 times
as wide as the unit interval of the earlier runs in the same worlds. This
script computes the factor exactly and measures the two intervals on the
same samples.

Usage
  pack_width.py exact
        EXACT. For a stratum of packs of given sizes whose units score
        independently with one variance: the expected mean squared distance
        of the resampled stratum mean from the sample's, over all resamples
        of whole packs, as a share of the true variance of the sample's
        mean. Its square root is a proxy on the scale of a standard
        deviation, for a mean that is linear in the units. It is not a
        factor on the width of a percentile interval, and not one for the
        procedure of H1, which is not linear (the other lab, 2026-12-13).
        Output:
        pack_width_exact.json
  pack_width.py run [reps=200] [B=1000] [BL=300] [seed=20261219]
        SYNTHETIC. 84 units, four participants, two programs, packs of 10
        and 11, everyone reads; the thirty worlds of the earlier runs. On
        each sample, through decide() of analysis.py: the unit interval, and
        the interval from resampled packs within program (four packs to a
        stratum) and within program and half (two), each at registered
        shares. Output: pack_width_run.json

Expected, written before the first run. Where calls and packs are not
disturbed, unit scores are independent, and the pack interval should be
about sqrt(1/2) = 0.71 of the unit interval's width with two packs to a
stratum and about sqrt(3/4) = 0.87 with four. Where calls are degraded the
scores of a pack move together, the pack interval should widen against the
unit interval, and under the heaviest disturbance of whole packs it should
be the wider of the two with four packs to a stratum. Whether it gets there
with two is not known.
"""
import itertools
import json
import math
import sys
from fractions import Fraction

import numpy as np

import analysis
import rule_sim2 as old
from rule_sim3 import halves


def factor(sizes):
    """Packs of these sizes, drawn with replacement as many times as there
    are packs. Units score independently with variance 1. The resampled mean
    less the sample's mean is the sum over packs of a_g * (mean of pack g),
    with a_g = c_g n_g / sum(c n) - n_g / N and the a_g summing to zero, so
    its expected square is the sum of a_g^2 / n_g. Averaged over the
    resamples with their multinomial chances, and divided by 1 / N.

    This is the mean squared distance from the sample's mean. With packs of
    equal size the resampled mean centres on the sample's and it is the
    variance of the resampled mean. With unequal packs it need not centre
    there, and this is then not that variance."""
    G, N = len(sizes), sum(sizes)
    total = Fraction(0)
    for c in itertools.product(range(G + 1), repeat=G):
        if sum(c) != G:
            continue
        ways = math.factorial(G)
        for x in c:
            ways //= math.factorial(x)
        drawn = sum(x * n for x, n in zip(c, sizes))
        a = [Fraction(x * n, drawn) - Fraction(n, N) for x, n in zip(c, sizes)]
        assert sum(a) == 0
        total += Fraction(ways, G ** G) * sum(v * v / n for v, n in zip(a, sizes))
    return total * N


def exact():
    out = {}
    for name, sizes in (("two packs of 10", (10, 10)), ("two packs, 10 and 11", (10, 11)), ("two packs, 6 and 15", (6, 15)),
                        ("three packs of 7", (7, 7, 7)), ("four packs of 10", (10, 10, 10, 10)),
                        ("four packs, 10, 10, 11 and 11", (10, 10, 11, 11)), ("five packs of 8", (8,) * 5),
                        ("six packs of 7", (7,) * 6), ("eight packs of 5", (5,) * 8)):
        f = factor(sizes)
        G = len(sizes)
        if len(set(sizes)) == 1:
            assert f == Fraction(G - 1, G), (name, f)           # the textbook factor, where packs are equal
        out[name] = dict(packs=G, sizes=list(sizes), share_of_the_true_variance=str(f),
                         as_a_number=round(float(f), 5), sd_scale_proxy=round(math.sqrt(f), 4))
        print(f"{name:32s} variance x {str(f):>12s} = {float(f):.4f}   sd scale x {math.sqrt(f):.3f}")
    json.dump(dict(what="expected squared distance of the resampled stratum mean from the sample's mean, over resamples of whole "
                        "packs, as a share of the true variance of the sample's mean, for units that score independently. With equal "
                        "packs it is the variance of the resampled mean. Its square root is a proxy on the scale of a standard "
                        "deviation for a linear mean, not a factor on the width of a percentile interval", results=out),
              open("pack_width_exact.json", "w"), indent=1)


def run(a):
    reps = int(a[0]) if a else 200
    B = int(a[1]) if len(a) > 1 else 1000
    BL = int(a[2]) if len(a) > 2 else 300
    seed = int(a[3]) if len(a) > 3 else 20261219
    F, P, K, n, delta = 4, 2, 11, 84, 0.05
    lead = analysis.LEVELS[0]
    vendor = list(range(F))
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            w = dict(unit=np.zeros(reps), four=np.zeros(reps), two=np.zeros(reps))
            for i in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, dict(base, **shock))
                half = halves(prog, pack)
                r = analysis.decide(analysis.H1(X, vendor, prog, "mean"), prog, half, pack, rng, delta, B=B, B_pack=B,
                                    B_left_out=BL, also_packs_within_half=True, registered_shares=True)
                reg = r["with_registered_shares"]
                assert reg["packs_within_program"]["undefined"] == 0 and reg["packs_within_program_and_half"]["undefined"] == 0
                w["unit"][i] = r["interval"][lead][1] - r["interval"][lead][0]
                w["four"][i] = reg["packs_within_program"]["interval"][1] - reg["packs_within_program"]["interval"][0]
                w["two"][i] = (reg["packs_within_program_and_half"]["interval"][1]
                               - reg["packs_within_program_and_half"]["interval"][0])
            row = dict(mean_width_unit=round(float(w["unit"].mean()), 5),
                       mean_width_packs_within_program=round(float(w["four"].mean()), 5),
                       mean_width_packs_within_program_and_half=round(float(w["two"].mean()), 5),
                       ratio_four_packs_to_a_stratum=round(float(w["four"].mean() / w["unit"].mean()), 4),
                       ratio_two_packs_to_a_stratum=round(float(w["two"].mean() / w["unit"].mean()), 4),
                       share_of_runs_pack_interval_wider_four=round(float((w["four"] > w["unit"]).mean()), 4),
                       share_of_runs_pack_interval_wider_two=round(float((w["two"] > w["unit"]).mean()), 4))
            out[f"{bname} | {sname}"] = row
            print(f"{bname:26s} {sname:62s} unit {row['mean_width_unit']:.4f} | four packs to a stratum x "
                  f"{row['ratio_four_packs_to_a_stratum']:.3f} (wider in {row['share_of_runs_pack_interval_wider_four']:.2f}) | "
                  f"two x {row['ratio_two_packs_to_a_stratum']:.3f} (wider in {row['share_of_runs_pack_interval_wider_two']:.2f})",
                  flush=True)
    json.dump(dict(F=F, P=P, K=K, n=n, delta=delta, reps=reps, B=B, BL=BL, seed=seed, ties="mean", shares="registered",
                   results=out), open("pack_width_run.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == "exact":
        exact()
    elif a and a[0] == "run":
        run(a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

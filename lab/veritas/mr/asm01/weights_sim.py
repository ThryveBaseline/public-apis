#!/usr/bin/env python3
"""ASM-01 design check: is the cost of unread units the design's, or the weights'?

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. analysis.py, rule_sim2.py, rule_sim3.py, reads_sim.py and
their outputs stay as they were. Point estimates only: no interval, no
verdict, no rule is tried here.

Why this exists. reads_sim.py showed that when two of four participants read
only the core, the 84 extra participant-units of the extension buy H1 about
nothing over the core alone. The statistic of section 9.1 gives every unit the
same weight. An extension unit then rests on one pair where a core unit rests
on six, and counts as much. Section 21 set aside another reading of the same
sentence: the mean over every pair-and-unit cell, in which a unit counts in
proportion to the pairs that read it. Before the design is blamed, the
weights have to be tried.

For each layout and each of the thirty worlds this script draws R data sets
and computes, on the same data:
  full     everyone read everything (not available to a ragged design)
  unit     as read, one weight per unit (section 9.1 as agreed)
  core     as read, the core units alone
  cell     as read, a unit weighted by the number of pairs that read it
and, on separate draws from the same world,
  common   a smaller sample that everyone reads, at about the same number of
           participant-units as the ragged design
It reports the mean of each (what it estimates) and its standard deviation
(how tightly), and the root mean squared distance from the mean of full.

Written before the run. If unit scores on core units have variance v, and on
extension units e, then with halves of h units the variances are: core v/h;
unit (v + e)/(4h); cell, with six pairs against one, (36v + e)/(49h). The
widths in hand put the pooled interval level with the core's, which makes e
about 3v. Then cell should have about 0.80 of unit's variance (0.89 of its
standard deviation), and a common sample of 63 about 0.67 (0.82). With one of
four skipping, three pairs of six stand behind an extension unit, e is
nearer 1.4v, and cell and unit should be about level. So: the other weights
should recover part of the loss where one pair stands behind a unit, and a
common sample should still be tighter. The run can show otherwise.

Usage
  weights_sim.py run F P K who m Km [R=4000] [seed=20261215]
        the ragged design: 84 units, K to a pack, who = lastN or firstN skip
        the extension. The common sample: m units, Km to a pack.
        Output: weights_sim_F{F}_P{P}_K{K}_{who}.json
"""
import json
import sys

import numpy as np

import analysis
import rule_sim2 as old
from rule_sim3 import halves, skip_extension

KINDS = ("full", "unit", "core", "cell", "common")


def run(a):
    F, P, K, who, m, Km = int(a[0]), int(a[1]), int(a[2]), a[3], int(a[4]), int(a[5])
    R = int(a[6]) if len(a) > 6 else 4000
    seed = int(a[7]) if len(a) > 7 else 20261215
    n = 84
    k = int(who[-1])
    skips = list(range(F - k, F)) if who.startswith("last") else list(range(k))
    assert who in (f"last{k}", f"first{k}") and 0 < k < F - 1
    vendor = list(range(F))
    rng = np.random.default_rng(seed)
    out = {}
    pairs_core = pairs_ext = None
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            sc = dict(base, **shock)
            t = {x: np.zeros(R) for x in KINDS}
            for i in range(R):
                X, prog, pack = old.gen(rng, n, F, P, K, sc)
                half = halves(prog, pack)
                t["full"][i] = analysis.H1(X, vendor, prog, "mean").scores().mean()
                st = analysis.H1(skip_extension(X, half, skips), vendor, prog, "mean")
                s = st.scores()
                assert not np.isnan(s).any()
                t["unit"][i] = s.mean()
                t["core"][i] = s[half == 0].mean()
                t["cell"][i] = float((st.eligible * s).sum() / st.eligible.sum())
                if pairs_core is None:
                    pairs_core, pairs_ext = int(st.eligible[half == 0][0]), int(st.eligible[half == 1][0])
                    assert (st.eligible[half == 0] == pairs_core).all() and (st.eligible[half == 1] == pairs_ext).all()
                Xm, pm, _ = old.gen(rng, m, F, P, Km, sc)
                t["common"][i] = analysis.H1(Xm, vendor, pm, "mean").scores().mean()
            target = float(t["full"].mean())
            row = {}
            for x in KINDS:
                row["mean_" + x] = round(float(t[x].mean()), 5)
                row["sd_" + x] = round(float(t[x].std(ddof=1)), 5)
                row["rmse_from_full_mean_" + x] = round(float(np.sqrt(np.mean((t[x] - target) ** 2))), 5)
            for x in ("core", "cell", "common", "full"):
                row[f"variance_{x}_over_unit"] = round(float(t[x].var(ddof=1) / t["unit"].var(ddof=1)), 4)
            key = f"{bname} | {sname}"
            out[key] = row
            print(f"{key:86s} " + " ".join(f"{x} {row['mean_' + x]:+.4f}/{row['sd_' + x]:.4f}" for x in KINDS)
                  + " | var/unit: " + " ".join(f"{x} {row[f'variance_{x}_over_unit']:.2f}" for x in ("core", "cell", "common", "full")),
                  flush=True)
    json.dump(dict(F=F, P=P, K=K, who=who, participants_that_skip_the_extension=skips, n=n, common_sample_units=m,
                   common_sample_units_per_pack=Km, participant_units_read_ragged=F * n - k * (n // 2),
                   participant_units_read_common=F * m, pairs_behind_a_core_unit=pairs_core,
                   pairs_behind_an_extension_unit=pairs_ext, ties="mean", data_sets_per_world=R, seed=seed, results=out),
              open(f"weights_sim_F{F}_P{P}_K{K}_{who}.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == "run":
        run(a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

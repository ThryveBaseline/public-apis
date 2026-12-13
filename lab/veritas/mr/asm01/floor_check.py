#!/usr/bin/env python3
"""ASM-01 design check: can the headline refute H1 when there are no events?

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.

Why this exists. Section 9.3 says that with no events at all a refutation at
the margin needs 59 units: 1 - 0.05^(1/59) is under 0.05 and 1 - 0.05^(1/58)
is not. The other lab pointed out on 2026-12-13 that this is the threshold of
the unit rule alone. The headline repeats the unit rule with each pack left
out, and where every unit scores zero the upper end with pack g left out is
1 - 0.05^(1/(N - n_g)). So the headline can refute only where the sample
less its largest pack still holds 59 units, and the statistic is still
defined after each removal. It gave the case of 63 units with a largest pack
of 8, by arithmetic and from the source, without running it. This script
runs that case and its neighbours through decide() of analysis.py, and
prints the check a registration would show for a layout.

Expected, written before the first run: the unit rule refutes from 59 units
up and not below; the headline refutes exactly where N less the largest pack
is 59 or more; 63 units in packs of 8 give a refutation by the unit rule and
an unresolved headline.

Seen on the first run and not expected when the script was written: with two
of four participants skipping the extension, 84 units in packs of 10 and 11
give an unresolved headline although 73 units remain without the largest
pack. The cause is the one section 23 found. Packs resampled within a
program, as 9.2 is written, leave the statistic undefined in about 12% of
the resamples of that layout, each undefined resample is counted at the worst
value, and the interval from resampled packs then runs from -0.5 to 1 and
agrees with no verdict. With packs resampled within program and half, the
candidate, the headline refutes. The script now records both headlines, and
the layouts of the first run were changed so that neighbours differ (66
units at most 8 to a pack and 66 at most 7 are the same layout).

Usage: floor_check.py          writes floor_check.json
"""
import json

import numpy as np

import analysis
import rule_sim2 as old
from rule_sim3 import halves, skip_extension

DELTA = 0.05


def upper_end(n, alpha=analysis.LEVELS[0]):
    """The upper end of 9.2 for n units that all score zero, on the scale of
    H1 (scores from -0.5 to 1)."""
    return analysis.cp_upper(0, n, alpha)


def units_needed(delta=DELTA, alpha=analysis.LEVELS[0]):
    n = 1
    while upper_end(n, alpha) >= delta:
        n += 1
    return n


def preflight(pack, delta=DELTA, alpha=analysis.LEVELS[0]):
    """What a registration would show for a layout of primary units before
    any read: whether a sample with no events can be refuted by the unit
    rule, and whether enough units are left with each pack left out.

    The second is a condition on sizes only. It does not say that the
    headline is defined or decided: where participants skip units, resampled
    packs can leave the statistic undefined and the headline unresolved (the
    other lab, 2026-12-13). The row of a layout carries the decision the
    module actually reached beside it."""
    pack = np.asarray(pack)
    sizes = sorted(int((pack == g).sum()) for g in np.unique(pack))
    n, need = int(pack.size), units_needed(delta, alpha)
    return dict(units=n, packs=len(sizes), pack_sizes=sizes, units_needed_with_no_events=need,
                upper_end_all=round(upper_end(n, alpha), 5),
                unit_rule_can_refute=bool(upper_end(n, alpha) < delta),
                units_left_without_the_largest_pack=n - sizes[-1],
                largest_upper_end_with_a_pack_left_out=round(upper_end(n - sizes[-1], alpha), 5),
                enough_units_left_without_the_largest_pack=bool(upper_end(n - sizes[-1], alpha) < delta),
                units_short_for_the_headline=max(0, need + sizes[-1] - n))


def main():
    F, P = 4, 2
    vendor = list(range(F))
    rng = np.random.default_rng(20261218)
    lead = analysis.LEVELS[0]
    need = units_needed()
    out = dict(delta=DELTA, level=lead, units_needed_with_no_events=need,
               upper_end_by_units={str(n): round(upper_end(n), 5) for n in (49, 52, 55, 58, 59, 60, 63, 66, 67, 73, 74, 84)},
               layouts={})
    assert upper_end(need) < DELTA <= upper_end(need - 1)
    print(f"with no events the unit rule refutes from {need} units: upper end {upper_end(need):.5f} at {need}, "
          f"{upper_end(need - 1):.5f} at {need - 1}")
    # every draw of every participant alike, so every unit scores zero
    # K is the most units a pack may hold; the layout splits a program into packs as evenly as it can
    for n, K, skips in ((84, 11, []), (84, 11, [2, 3]), (74, 10, []), (72, 8, []), (67, 8, []), (66, 7, []), (65, 7, []),
                        (64, 8, []), (63, 8, []), (63, 11, []), (63, 4, []), (60, 8, []), (59, 8, []), (58, 8, []),
                        (49, 7, [])):
        prog, pack = old.layout(n, P, K)
        half = halves(prog, pack)
        pf = preflight(pack)
        for fill in (0.0, 1.0):
            X = np.full((F, 2, n), fill)
            if skips:
                X = skip_extension(X, half, skips)
            st = analysis.H1(X, vendor, prog, "mean")
            assert not st.problems() and np.allclose(st.scores(), 0.0)
            r = analysis.decide(st, prog, half, pack, rng, DELTA, B=2000, B_pack=2000, B_left_out=300,
                                also_packs_within_half=True, registered_shares=True)
            # the module does what the arithmetic says
            assert (r["unit_verdict"][lead] == -1) == pf["unit_rule_can_refute"], (n, K, r["unit_verdict"])
            assert abs(r["interval"][lead][1] - upper_end(n)) < 1e-12
            # with fewer packs than MIN_PACKS_TO_RESAMPLE the module resamples no packs, and the
            # headline rests on the unit rule and on leaving each pack out
            cand = r["candidate_packs_resampled_within_half"]
            cand_headline = r["headline"] if cand is None else cand["headline"]
            if not skips:
                assert (r["headline"] == -1) == pf["enough_units_left_without_the_largest_pack"], (n, K, r["headline"])
            assert (cand_headline == -1) == pf["enough_units_left_without_the_largest_pack"], (n, K, cand_headline)
            if cand is not None:
                assert r["with_registered_shares"]["packs_within_program_and_half"]["headline"] == cand_headline
            if pf["unit_rule_can_refute"] and not pf["enough_units_left_without_the_largest_pack"]:
                big = [g for g in np.unique(pack) if n - int((pack == g).sum()) < need]
                assert sorted(r["packs_left_out_that_change_the_verdict"]) == sorted(big)
        name = f"{n} units, at most {K} to a pack" + (", two of four skip the extension" if skips else "")
        row = dict(pf, complete_decision_with_no_events=dict(
                       headline=analysis.VERDICT[r["headline"]],
                       refuted=bool(r["headline"] == -1),
                       why_not=None if r["headline"] == -1 else
                       ("too few units are left without the largest pack" if not pf["enough_units_left_without_the_largest_pack"]
                        else "resampled packs left the statistic undefined too often" if r["pack_resamples_undefined"]
                        else "see the fields below")),
                   unit_verdict=analysis.VERDICT[r["unit_verdict"][lead]], headline=analysis.VERDICT[r["headline"]],
                   headline_with_packs_resampled_within_program_and_half=analysis.VERDICT[cand_headline],
                   packs_resampled=cand is not None,
                   pack_resamples_undefined=r["pack_resamples_undefined"], pack_resamples=r["pack_resamples"],
                   upper_end_from_the_module=round(r["interval"][lead][1], 5),
                   packs_whose_removal_changes_the_verdict=len(r["packs_left_out_that_change_the_verdict"]),
                   packs_whose_removal_leaves_it_undefined=len(r["packs_left_out_that_leave_it_undefined"]),
                   pack_resampled_interval=[round(v, 5) for v in r["pack_resampled_interval"]]
                   if r["pack_resampled_interval"] else None)
        out["layouts"][name] = row
        print(f"{name:60s} packs {pf['pack_sizes']} | all: {pf['upper_end_all']:.5f} {row['unit_verdict']:10s} | "
              f"less the largest pack: {pf['units_left_without_the_largest_pack']} units, "
              f"{pf['largest_upper_end_with_a_pack_left_out']:.5f} | headline {row['headline']}, "
              f"with the candidate resampling {row['headline_with_packs_resampled_within_program_and_half']}")
    json.dump(out, open("floor_check.json", "w"), indent=1)


if __name__ == "__main__":
    main()

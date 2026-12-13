"""ASM-01: cases for analysis.py that are small enough to work by hand, and
a count of ties. SYNTHETIC; no benchmark, unit or reader is involved.

Part 1. Each case states the answer in a comment and asserts it.
Part 2. How often the two members of a pair have exactly equal recall on
        the other programs, so that "the member with the higher recall"
        (section 9.1) does not name one, and how far the statistic moves
        with the way a tie is broken: to the first listed, to the second
        listed, or by taking the mean of the two. Counted in rule_sim2.py's
        worlds.

Part 3. The same reads listed in the other order: how far the two ends of
        the unit interval move, and how often the verdict or the sign
        changes, under each rule for ties. The resamples are the same for
        every variant, so nothing differs but the order of the list.

Usage: analysis_cases.py            writes analysis_cases.json
"""
import itertools
import json

import numpy as np

import analysis as A
import rule_sim2 as old
import rule_sim3 as r3


def refuses(fn, what):
    try:
        fn()
    except ValueError as e:
        print(f"  refused, as it should: {what} ({e})")
        return 1
    raise SystemExit(f"should have refused: {what}")


def part1():
    rng = np.random.default_rng(1)
    prog = np.repeat([0, 1], 4)
    done = 0

    # 1. Vendor 0 convicts every unit in both draws, vendor 1 nothing. The weaker adds nothing and the
    #    stronger's draws agree, so every score is 0.
    X = np.zeros((2, 2, 8)); X[0] = 1
    assert np.allclose(A.H1(X, [0, 1], prog, "first").scores(), 0); done += 1

    # 2. Vendor 0 convicts units 0 to 5 in both draws; vendor 1 convicts units 6 and 7 in both draws.
    #    Program 0 is units 0-3, program 1 is units 4-7. Held-out program 1: on units 0-3 vendor 0 has
    #    recall 1 and vendor 1 recall 0, so s is vendor 0; on units 6 and 7 w convicts and s does not in
    #    all four draw pairs, score 1; units 4 and 5 score 0. Held-out program 0: on units 4-7 both have
    #    recall one half, a tie, which goes to the first listed; s is vendor 0 and units 0-3 score 0.
    #    Mean 2/8.
    X = np.zeros((2, 2, 8)); X[0, :, :6] = 1; X[1, :, 6:] = 1
    d = A.H1(X, [0, 1], prog, "first").scores()
    assert np.allclose(d, [0, 0, 0, 0, 0, 0, 1, 1]); done += 1

    # 2b. The same reads with the participants listed the other way round. Under "first" the tie now goes
    #     to the vendor that convicts units 6 and 7 only, and units 0-3 score 1 each: the mean moves from
    #     2/8 to 6/8 with nothing changed but the order of a list. Under "mean" the tied half scores the
    #     mean of the two ways round, 1/2 on units 0-3, and the result is 4/8 in either order.
    d = A.H1(X[::-1], [1, 0], prog, "first").scores()
    assert np.allclose(d, [1, 1, 1, 1, 0, 0, 1, 1])
    for Xo, vo in ((X, [0, 1]), (X[::-1], [1, 0])):
        assert np.allclose(A.H1(Xo, vo, prog, "mean").scores(), [.5, .5, .5, .5, 0, 0, 1, 1])
    done += 1

    # 3. The two ends of the score. s convicts in one draw only and w never: 0 - 1/2. And w convicts in
    #    both draws, s in neither: 1.
    X = np.zeros((2, 2, 8)); X[0, 0, :] = 1
    assert np.allclose(A.H1(X, [0, 1], prog, "first").scores(), A.H1.lo); done += 1
    X = np.zeros((2, 2, 8)); X[1] = 1
    assert np.allclose(A.H1(X, [0, 1], prog, "first").e[(0, 1)], A.H1.hi); done += 1

    # 4-6. Inputs the module refuses. Until 2026-12-13 a unit one participant had not read was refused
    #      as well; it is now handled (cases 12 to 17), and what is refused is the old rule for ties on
    #      such input, which exists only to reproduce outputs that had no unread unit.
    done += refuses(lambda: A.H1(X, [0, 0], prog, "first"), "two participants of one vendor")
    Y = X.copy(); Y[0, 0, 0] = np.nan
    done += refuses(lambda: A.H1(Y, [0, 1], prog, "first"), "ties to the first listed, with an unread unit")
    done += refuses(lambda: A.H1(X, [0, 1], np.zeros(8, int), "first"), "one program only")

    # 7. The exact interval. None of 84: 0 to 1 - 0.05^(1/84). All 84: 0.05^(1/84) to 1. Three of 84:
    #    the ends are where the binomial tails are exactly 5%. On the scale -1, +1 it is the same interval moved.
    L, U = A.exact_share_interval(0, 84, 0.05); assert L == 0 and abs(U - (1 - .05 ** (1 / 84))) < 1e-9
    L, U = A.exact_share_interval(84, 84, 0.05); assert U == 1 and abs(L - .05 ** (1 / 84)) < 1e-9
    L, U = A.exact_share_interval(3, 84, 0.05)
    assert abs(A.binom_cdf(3, 84, U) - 0.05) < 1e-9 and abs((1 - A.binom_cdf(2, 84, L)) - 0.05) < 1e-9
    L2, U2 = A.exact_share_interval(3, 84, 0.05, -1, 1)
    assert abs(L2 - (-1 + 2 * L)) < 1e-12 and abs(U2 - (-1 + 2 * U)) < 1e-12; done += 1

    # 8. The other lab's first counterexample: 84 units all scoring -1 on a score between -1 and 1.
    #    Upper end -1 + 2 (1 - 0.05^(1/84)) = -0.930, which does not exclude a mean of -0.94.
    Lg, Ug = A.nearly_constant(np.full(84, -1.0), -1.0, -1.0, 0.05, -1.0, 1.0)
    assert Lg == -1 and abs(Ug - (-1 + 2 * (1 - .05 ** (1 / 84)))) < 1e-9 and Ug > -0.94; done += 1

    # 9. A score declared two-valued goes through the exact interval, and the result says so.
    prog = np.repeat([0, 1], 42)
    sizes = [9, 9, 8, 8, 8]
    pack = np.concatenate([np.repeat(np.arange(5), sizes), 5 + np.repeat(np.arange(5), sizes)])
    half = pack % 2
    y = np.zeros(84); y[:3] = 1
    r = A.decide(A.Fixed(y, 0, 1, two_valued=(0, 1)), prog, half, pack, rng, delta=0.2, B=500)
    assert r["exact_interval_used"] and abs(r["interval"][0.05][1] - U) < 1e-12 and r["unit_verdict"][0.05] == -1
    done += 1

    # 10. A verdict carried by one pack. Every find is in pack 0: 9 of 84. Against a margin of 0.04 the
    #     unit rule says supported; without pack 0 nothing is left, so the headline is unresolved and
    #     pack 0 is named.
    y = np.zeros(84); y[pack == 0] = 1
    r = A.decide(A.Fixed(y, 0, 1), prog, half, pack, rng, delta=0.04, B=2000)
    assert r["unit_verdict"][0.05] == 1 and r["headline"] == 0 and 0 in r["packs_left_out_that_change_the_verdict"]
    assert r["headline_sign"] == 0 and 0 in r["packs_left_out_that_change_the_sign"]
    print("  " + "\n  ".join(A.report(r))); done += 1

    # 10b. The sign removed while the verdict stands (the other lab's request). The same reads against a
    #      margin of 0.5: the unit rule says refuted and above the floor. Without pack 0 every score is 0,
    #      so the verdict is still refuted and the lower end is 0: the sign is no longer above the floor.
    #      The headline keeps "refuted", gives the sign as unresolved, and the report names pack 0 for the
    #      sign and for nothing else.
    r = A.decide(A.Fixed(y, 0, 1), prog, half, pack, rng, delta=0.5, B=2000)
    assert r["unit_verdict"][0.05] == -1 and r["headline"] == -1 and not r["packs_left_out_that_change_the_verdict"]
    assert r["unit_sign"][0.05] == 1 and r["headline_sign"] == 0 and r["packs_left_out_that_change_the_sign"] == [0]
    assert r["pack_resampled_sign"] == 0 and r["pack_resampled_verdict"] == -1
    lines = A.report(r)
    assert any(l == "packs whose removal changes the sign: 0" for l in lines)
    assert any(l.startswith("resampled packs give for the sign:") for l in lines)
    assert not any("changes the verdict" in l or l.startswith("resampled packs give:") for l in lines)
    print("  " + "\n  ".join(lines)); done += 1

    # 11. A pack that spans two programs is refused.
    bad = pack.copy(); bad[41] = 5
    done += refuses(lambda: A.decide(A.Fixed(y, 0, 1), prog, half, bad, rng, delta=0.04, B=100), "a pack in two programs")
    done += part1_unread(rng)
    done += part1_shares()
    print(f"part 1: {done} cases pass")
    return done


def part1_shares():
    """Resampled packs with registered shares (found by the other lab, 2026-12-13). Its own generator,
    so that nothing drawn elsewhere in this file moves."""
    rng = np.random.default_rng(3)
    done = 0
    # 19. The other lab's example. One program; core packs of one and two units, every score 0;
    #     extension packs of one and one, every score 1. The mean is 2/5. Packs are resampled within
    #     core and within extension, two draws in each. Drawing the small core pack twice leaves two
    #     core units and the resample's mean is 2/4; the large one twice leaves four, 2/6; one of each,
    #     2/5, with chances 1/4, 1/4 and 1/2. Neither half's mean moved. With registered shares every
    #     resample gives 2/5.
    prog = np.zeros(5, int); half = np.array([0, 0, 0, 1, 1]); pack = np.array([0, 1, 1, 2, 3])
    f = A.Fixed(np.array([0, 0, 0, 1, 1.0]), 0, 1)
    W = A.pack_weights(rng, prog, pack, 4000, half)
    got = np.round(f.boot(W), 12)
    assert set(got) == {round(1 / 3, 12), 0.4, 0.5}
    assert abs((got == 0.4).mean() - 0.5) < 0.04 and abs((got == 0.5).mean() - 0.25) < 0.04
    assert np.allclose(f.boot(W, strata=A.pack_strata(prog, half)), 0.4, atol=1e-15); done += 1

    # 20. Scores that differ inside a half. Core: the pack of one unit scores 1, the pack of two scores
    #     0 and 0. Extension: one pack scores 1, the other 0. Core mean 1/3, extension mean 1/2, and
    #     the sample's mean is (3 * 1/3 + 2 * 1/2) / 5 = 2/5. In a resample the core mean c is 1 (small
    #     pack twice, chance 1/4), 1/3 (one of each, 1/2) or 0 (large twice, 1/4); the extension mean
    #     e is 1, 1/2 or 0 with the same chances. With registered shares the resample gives
    #     (3c + 2e) / 5: 0, 1/5, 2/5, 3/5, 4/5 or 1, with chances 1/16, 4/16, 5/16, 3/16, 2/16, 1/16.
    #     As coded it also gives 3/4, 1/2, 1/3 and 1/6, which the two halves' means cannot give at
    #     the shares the sample fixed.
    f = A.Fixed(np.array([1, 0, 0, 1, 0.0]), 0, 1)
    W = A.pack_weights(rng, prog, pack, 8000, half)
    reg = np.round(f.boot(W, strata=A.pack_strata(prog, half)), 12)
    assert set(reg) == {0.0, 0.2, 0.4, 0.6, 0.8, 1.0}
    for value, chance in ((0.0, 1 / 16), (0.2, 4 / 16), (0.4, 5 / 16), (0.6, 3 / 16), (0.8, 2 / 16), (1.0, 1 / 16)):
        assert abs((reg == value).mean() - chance) < 4 * (chance * (1 - chance) / 8000) ** 0.5
    assert {0.75, 0.5, round(1 / 3, 12), round(1 / 6, 12)} <= set(np.round(f.boot(W), 12)); done += 1

    # 21. The same point through H1 and decide(). Two participants of different vendors; two programs,
    #     each with core packs of one and two units and extension packs of one and one: ten units in
    #     eight packs. A convicts every core unit of program 0 and nothing else; B every core unit of
    #     program 1 and nothing else. On program 1 the stronger is A (its recall on program 0 is
    #     higher), and B convicts the core units where A does not: 1 on a core unit, 0 on an extension
    #     unit. On program 0 the same with the names exchanged. Every core unit scores 1 and every
    #     extension unit 0, and the statistic is the share of core units: 6/10. With packs resampled
    #     within program and half, every resample holds a core unit of each program and the scores
    #     stay as they are. With registered shares the share cannot move: the interval is 0.6 to 0.6.
    #     As coded, a program's core units number 2, 3 or 4 with chances 1/4, 1/2, 1/4 against two
    #     extension units, so the share runs from 4/8 to 8/12, each end with chance 1/16, which is
    #     over 5%: the interval is 0.5 to 0.667.
    prog = np.repeat([0, 1], 5); half = np.tile([0, 0, 0, 1, 1], 2); pack = np.array([0, 1, 1, 2, 3, 4, 5, 5, 6, 7])
    X = np.zeros((2, 2, 10)); X[0][:, (prog == 0) & (half == 0)] = 1; X[1][:, (prog == 1) & (half == 0)] = 1
    st = A.H1(X, [0, 1], prog, "mean")
    assert np.allclose(st.scores(), (half == 0).astype(float))
    r = A.decide(st, prog, half, pack, rng, delta=0.05, B=4000, also_packs_within_half=True, registered_shares=True)
    cod = r["candidate_packs_resampled_within_half"]["interval"]
    reg = r["with_registered_shares"]["packs_within_program_and_half"]
    assert abs(r["estimate"] - 0.6) < 1e-12 and abs(cod[0] - 0.5) < 1e-12 and abs(cod[1] - 2 / 3) < 1e-12
    assert abs(reg["interval"][0] - 0.6) < 1e-12 and abs(reg["interval"][1] - 0.6) < 1e-12 and reg["undefined"] == 0
    assert set(r["with_registered_shares"]) == {"packs_within_program", "packs_within_program_and_half"}
    # without the option nothing is added, and the same seed gives the same result proper
    r0 = A.decide(st, prog, half, pack, np.random.default_rng(8), delta=0.05, B=500, also_packs_within_half=True)
    r1 = A.decide(st, prog, half, pack, np.random.default_rng(8), delta=0.05, B=500, also_packs_within_half=True,
                  registered_shares=True)
    assert r0["with_registered_shares"] is None and {k: v for k, v in r1.items() if k != "with_registered_shares"} == \
        {k: v for k, v in r0.items() if k != "with_registered_shares"}; done += 1

    # 22. Registered shares refuse weights that are not whole counts, and strata that span programs.
    done += refuses(lambda: st.boot(np.full((2, 10), 0.5), strata=A.pack_strata(prog, half)), "weights that are not whole counts")
    done += refuses(lambda: st.boot(np.ones((2, 10)), strata=half), "a stratum in two programs")
    print(f"  registered shares: {done} cases")
    return done


def part1_unread(rng):
    """Units a participant did not read (section 9.1, agreed 2026-12-13)."""
    done = 0
    nan = np.nan
    prog = np.repeat([0, 1], 4)
    half = np.array([0, 0, 1, 1, 0, 0, 1, 1])           # core: units 0, 1, 4, 5; extension: 2, 3, 6, 7
    pack = np.array([0, 0, 1, 1, 2, 2, 3, 3])

    # 12. Three participants of three vendors, both draws alike. A convicts units 0-5, B units 6 and 7,
    #     C units 0 and 4. C did not read the extension. Core units have three pairs behind them, the
    #     extension one (A, B).
    #     Pair (A, B): held-out program 0, on units 4-7 both have recall one half, a tie, so units 0-3
    #       score the mean of the two ways round: (0 + 1) / 2. Held-out program 1: A has recall 1 on
    #       units 0-3 and B none, s is A; units 6 and 7 score 1, units 4 and 5 score 0.
    #     Pair (A, C), on the core only: A is the stronger each time (1 against 1/2 on the two common
    #       units of the other program) and C convicts nothing A does not: 0 on units 0, 1, 4, 5.
    #     Pair (B, C), on the core only: C is the stronger (1/2 against 0) and B convicts no core unit: 0.
    #     Unit scores: (1/2 + 0 + 0) / 3 = 1/6 on units 0 and 1; 1/2 on units 2 and 3; 0 on 4 and 5;
    #     1 on 6 and 7. Mean 10/3 / 8 = 5/12. Core 1/12, extension 3/4, each with weight one half.
    X = np.zeros((3, 2, 8)); X[0, :, :6] = 1; X[1, :, 6:] = 1; X[2, :, [0, 4]] = 1
    Xc = X.copy(); Xc[2][:, half == 1] = nan
    st = A.H1(Xc, [0, 1, 2], prog, "mean")
    want = np.array([1 / 6, 1 / 6, 1 / 2, 1 / 2, 0, 0, 1, 1])
    assert np.allclose(st.scores(), want) and abs(st.scores().mean() - 5 / 12) < 1e-12 and not st.problems()
    assert list(st.eligible) == [3, 3, 1, 1, 3, 3, 1, 1]
    # the same reads listed in another order
    for order in ([2, 1, 0], [1, 2, 0]):
        assert np.allclose(A.H1(Xc[order], order, prog, "mean").scores(), want)
    # 12b. What the rule is not. An unread unit scored as "not convicted" gives 7/24: pair (B, C) then
    #      has B the stronger on program 0 and C adds unit 0; on program 1 C the stronger and B adds
    #      units 6 and 7. And the mean over every pair-and-unit cell gives 4/16: the pair that read
    #      everything counts twice as much as the others.
    assert abs(A.H1(X, [0, 1, 2], prog, "mean").scores().mean() - 7 / 24) < 1e-12
    cells = [st.scores_of_pair(k)[st.common[k]] for k in st.pairs]
    assert abs(np.concatenate(cells).mean() - 4 / 16) < 1e-12
    done += 2

    # 13. The same through the whole procedure: the report shows each half, who read what, how many
    #     pairs stand behind a unit, and says what the pooled figure is.
    r = A.decide(st, prog, half, pack, rng, delta=0.05, B=2000)
    assert abs(r["estimate"] - 5 / 12) < 1e-12 and not r["undefined"] and r["undefined_resamples"] == 0
    assert abs(r["by_half"]["core"]["estimate"] - 1 / 12) < 1e-12 and abs(r["by_half"]["extension"]["estimate"] - 3 / 4) < 1e-12
    assert abs(sum(x["estimate"] * x["weight"] for x in r["by_half"].values()) - r["estimate"]) < 1e-12
    assert r["coverage"]["participants"][2] == {"core": [4, 4], "extension": [0, 4]}
    assert r["coverage"]["halves"]["extension"]["most_pairs"] == 1 and r["coverage"]["halves"]["core"]["fewest_pairs"] == 3
    lines = A.report(r)
    assert any(l.startswith("participant 2 read 4 of 4 core units, 0 of 4 extension units") for l in lines)
    assert any(l.startswith("the pooled figure describes the pairs the budget allowed") for l in lines)
    print("  " + "\n  ".join(lines)); done += 1

    # 14. A unit no pair read. Two participants, and one of them has not read unit 0: nothing is
    #     computed, the headline is unresolved and the reason is given. The unit is not dropped.
    Y = np.zeros((2, 2, 8)); Y[0] = 1; Y[1, :, 0] = nan
    r = A.decide(A.H1(Y, [0, 1], prog, "mean"), prog, half, pack, rng, delta=0.05, B=200)
    assert r["headline"] == 0 and r["headline_sign"] == 0 and r["interval"] is None and r["estimate"] is None
    assert r["undefined"] == ["1 unit(s) that no pair from different vendors read"]
    print("  " + "\n  ".join(A.report(r))); done += 1

    # 15. No common unit in the other programs. C read program 0 only. For pair (A, C) and for pair
    #     (B, C) the stronger member on program 0 would be chosen on units of program 1 that both read,
    #     and there are none. Every unit still has a pair behind it, (A, B); the result is unresolved
    #     all the same, with both pairs named, and no stronger member is picked another way.
    Y = X.copy(); Y[2][:, prog == 1] = nan
    st15 = A.H1(Y, [0, 1, 2], prog, "mean")
    assert (st15.eligible > 0).all() and len(st15.problems()) == 2 and np.isnan(st15.scores()[:4]).all()
    r = A.decide(st15, prog, half, pack, rng, delta=0.05, B=200)
    assert r["headline"] == 0 and len(r["undefined"]) == 2 and "participants 0 and 2" in r["undefined"][0]
    done += 1

    # 16. One draw only. C's second draw on unit 0 does not exist: C has not read unit 0, its first draw
    #     there is not used, and the count is reported.
    Y = Xc.copy(); Y[2, 1, 0] = nan
    st16 = A.H1(Y, [0, 1, 2], prog, "mean")
    assert list(st16.eligible) == [1, 3, 1, 1, 3, 3, 1, 1] and abs(st16.scores()[0] - 1 / 2) < 1e-12
    assert st16.coverage(half)["units_with_one_draw_only"] == 1
    done += 1

    # 17. Defined on the reads as they are, undefined with a pack left out, and undefined in some
    #     resamples. Two programs of eight units; packs 0 and 1 are the core and the extension of
    #     program 0, packs 2 and 3 of program 1. Nobody convicts anything, so every score is 0.
    prog = np.repeat([0, 1], 8)
    pack = np.repeat([0, 1, 2, 3], 4)
    half = pack % 2
    Z = np.zeros((3, 2, 16))
    # 17a. C read program 0 and pack 2. For pair (A, C) on program 0 the common units elsewhere are pack
    #      2. All 16 scores are 0, the bound gives an upper end of 1 - 0.05^(1/16) = 0.171, and against
    #      a margin of 0.5 the unit rule says refuted. With pack 2 left out the statistic is undefined:
    #      pack 2 is named and the headline is unresolved. No resample is undefined, because every
    #      resample of the stratum that is pack 2 holds four units of pack 2.
    Y = Z.copy(); Y[2][:, pack == 3] = nan
    r = A.decide(A.H1(Y, [0, 1, 2], prog, "mean"), prog, half, pack, rng, delta=0.5, B=2000)
    assert abs(r["interval"][0.05][1] - (1 - .05 ** (1 / 16))) < 1e-9 and r["unit_verdict"][0.05] == -1
    assert r["packs_left_out_that_leave_it_undefined"] == [2] and r["headline"] == 0 and r["undefined_resamples"] == 0
    assert 2 in r["packs_left_out_that_change_the_verdict"]
    lines = A.report(r)
    assert r["why_undefined_without"] == {2: ["participants 0 and 2 both read units of program 0 and no unit of any other program",
                                              "participants 1 and 2 both read units of program 0 and no unit of any other program"]}
    assert any(l.startswith("packs whose removal leaves the statistic undefined, so that neither the verdict nor the sign is given: 2 "
                            "(participants 0 and 2 both read units of program 0") for l in lines)
    print("  " + "\n  ".join(lines)); done += 1
    # 17c. The same layout with a verdict and a sign to lose. B and C are of one vendor, so the pairs
    #      are (A, B) and (A, C). A convicts every unit of program 1 and none of program 0. B and C
    #      convict every unit of program 0 and none of program 1. C has not read pack 3.
    #      Pair (A, B): on program 0 the stronger is A (recall 1 against 0 on program 1) and B convicts
    #        all eight where A convicts none: 1. On program 1 the stronger is B and A convicts all: 1.
    #      Pair (A, C): on program 0 the choice rests on pack 2, where A has recall 1 and C none, and C
    #        convicts all eight: 1. On units 8-11 it rests on program 0, C is the stronger, A convicts: 1.
    #      All sixteen scores are 1. The bound puts the lower end at 1 - 1.5 * (1 - 0.05^(1/16)) = 0.744:
    #      against a margin of 0.5, supported and above the floor. With any pack but pack 2 left out
    #      twelve scores of 1 remain and the lower end is 1 - 1.5 * (1 - 0.05^(1/12)) = 0.669: still
    #      supported. Without pack 2 the statistic is undefined, for the one pair (A, C). The headline
    #      gives neither verdict nor sign; pack 2 alone is named, for each, with the reason.
    Y = Z.copy(); Y[0][:, prog == 1] = 1; Y[1][:, prog == 0] = 1; Y[2][:, prog == 0] = 1; Y[2][:, pack == 3] = nan
    st17 = A.H1(Y, [0, 1, 1], prog, "mean")
    assert st17.pairs == [(0, 1), (0, 2)] and np.allclose(st17.scores(), 1.0)
    r = A.decide(st17, prog, half, pack, rng, delta=0.5, B=2000)
    assert abs(r["interval"][0.05][0] - (1 - 1.5 * (1 - .05 ** (1 / 16)))) < 1e-9 and r["interval"][0.05][1] == 1.0
    assert r["unit_verdict"][0.05] == 1 and r["unit_sign"][0.05] == 1 and r["headline"] == 0 and r["headline_sign"] == 0
    assert r["packs_left_out_that_change_the_verdict"] == [2] and r["packs_left_out_that_change_the_sign"] == [2]
    assert r["packs_left_out_that_leave_it_undefined"] == [2] and r["undefined_resamples"] == 0
    assert r["why_undefined_without"] == {2: ["participants 0 and 2 both read units of program 0 and no unit of any other program"]}
    lines = A.report(r)
    assert lines[0] == "headline: unresolved (sign unresolved), in these reads"
    assert lines[1].startswith("unit rule at 5%: supported (above the floor), interval +0.744 to +1.000")
    print("  " + "\n  ".join(lines)); done += 1
    # 17b. C read program 0 and one unit of program 1, unit 8. A resample of its stratum (units 8-11,
    #      four draws) misses unit 8 with chance (3/4)^4 = 0.316, and the choice for pairs (A, C) and
    #      (B, C) on program 0 is then undefined. Such resamples are counted at -0.5 for the lower end
    #      and at 1 for the upper: with a third of them undefined the interval is the whole range and
    #      the verdict is unresolved. The count is in the report.
    Y = Z.copy(); Y[2][:, 9:] = nan
    B = 4000
    r = A.decide(A.H1(Y, [0, 1, 2], prog, "mean"), prog, half, pack, rng, delta=0.5, B=B)
    share = r["undefined_resamples"] / B
    assert abs(share - 0.75 ** 4) < 4 * (0.316 * 0.684 / B) ** 0.5
    assert r["interval"][0.05] == (A.H1.lo, A.H1.hi) and r["unit_verdict"][0.05] == 0 and r["headline"] == 0
    lines = A.report(r)
    assert any(f"{r['undefined_resamples']} of {B} resamples of units left the statistic undefined (a pair with units to "
               "score in one program and no unit in common in any other); each was kept" in l for l in lines)
    assert not any("resamples of packs" in l for l in lines)
    print("  " + "\n  ".join(lines)); done += 1

    # 18. A pack that spans core and extension is refused.
    done += refuses(lambda: A.decide(A.Fixed(np.zeros(16), 0, 1), prog, np.arange(16) % 2, pack, rng, delta=0.04, B=100),
                    "a pack in both halves")
    return done


def stat_with_ties(st, rule):
    """The statistic of H1 with a tie in the choice of the stronger member
    broken by rule: 'first', 'second' or 'mean'."""
    tot = 0.0
    for a, b in st.pairs:
        for p in st.programs:
            te = st.prog == p
            ra, rb = st.rec[a, ~te].mean(), st.rec[b, ~te].mean()
            ab, ba = st.e[(a, b)][te].sum(), st.e[(b, a)][te].sum()
            if abs(ra - rb) < 1e-12:
                tot += dict(first=ab, second=ba, mean=(ab + ba) / 2)[rule]
            else:
                tot += ab if ra > rb else ba
    return tot / len(st.pairs) / st.prog.size


def part2(reps=2000):
    rng = np.random.default_rng(20261213)
    out = {}
    for (F, P), (name, base) in itertools.product(((4, 2), (6, 3)), old.BASE.items()):
        ties = total = runs_with_tie = 0
        gap = np.zeros(reps)
        for i in range(reps):
            X, prog, _ = old.gen(rng, 84, F, P, 10, base)
            rec = X.mean(axis=1)
            any_tie = False
            for a, b in itertools.combinations(range(F), 2):
                for p in range(P):
                    tr = prog != p
                    t = abs(rec[a, tr].mean() - rec[b, tr].mean()) < 1e-12
                    ties += t; total += 1; any_tie |= bool(t)
            runs_with_tie += any_tie
            st = A.H1(X, list(range(F)), prog, "first")
            first, second = stat_with_ties(st, "first"), stat_with_ties(st, "second")
            assert abs(first - st.scores().mean()) < 1e-12
            # the module's "mean" is the mean of the two, and does not move when the list is reversed
            mid = A.H1(X, list(range(F)), prog, "mean").scores().mean()
            back = A.H1(X[::-1], list(range(F))[::-1], prog, "mean").scores().mean()
            assert abs(mid - (first + second) / 2) < 1e-12 and abs(mid - back) < 1e-12
            assert abs(A.H1(X[::-1], list(range(F))[::-1], prog, "first").scores().mean() - second) < 1e-12
            gap[i] = abs(first - second)
        key = f"{F} vendors, {P} programs | {name}"
        out[key] = dict(share_of_comparisons_tied=round(ties / total, 4), share_of_runs_with_a_tie=round(runs_with_tie / reps, 4),
                        share_of_runs_where_the_order_moves_the_statistic=round(float((gap > 1e-12).mean()), 4),
                        gap_first_vs_second_mean=round(float(gap.mean()), 5),
                        gap_first_vs_second_99th_percentile=round(float(np.quantile(gap, 0.99)), 5),
                        gap_first_vs_second_largest=round(float(gap.max()), 5))
        print(f"part 2: {key:52s} tied comparisons {ties / total:.4f}; runs with a tie {runs_with_tie / reps:.3f}; "
              f"statistic moved by the order in {(gap > 1e-12).mean():.3f} of runs, by {gap.mean():.4f} on average, "
              f"99th percentile {np.quantile(gap, 0.99):.4f}, largest {gap.max():.4f}")
    return out


def part3(reps=500, B=1000, delta=0.05):
    rng = np.random.default_rng(20261214)
    lead = A.LEVELS[0]
    out = {}
    for (F, P), (name, base) in itertools.product(((4, 2), (6, 3)), old.BASE.items()):
        dL, dU = np.zeros(reps), np.zeros(reps)
        verdict_differs = sign_differs = 0
        for i in range(reps):
            X, prog, pack = old.gen(rng, 84, F, P, 10, base)
            _, strata = np.unique(np.stack([prog, r3.halves(prog, pack)]), axis=1, return_inverse=True)
            W = A.unit_weights(rng, np.asarray(strata).ravel(), B, np.ones(84, bool))
            v = list(range(F))
            iv = {}
            for ties, order in itertools.product(("first", "mean"), (1, -1)):
                st = A.H1(X[::order], v[::order], prog, ties)
                est = st.boot(W)
                iv[(ties, order)] = A.nearly_constant(st.scores(), float(np.quantile(est, lead)),
                                                      float(np.quantile(est, 1 - lead)), lead, st.lo, st.hi)
            assert max(abs(a - b) for a, b in zip(iv[("mean", 1)], iv[("mean", -1)])) < 1e-12
            (L1, U1), (L2, U2) = iv[("first", 1)], iv[("first", -1)]
            dL[i], dU[i] = abs(L1 - L2), abs(U1 - U2)
            verdict_differs += A.verdict(L1, U1, delta) != A.verdict(L2, U2, delta)
            sign_differs += A.sign(L1, U1) != A.sign(L2, U2)
        key = f"{F} vendors, {P} programs | {name}"
        out[key] = dict(share_of_runs_where_an_end_moves=round(float(((dL > 1e-12) | (dU > 1e-12)).mean()), 4),
                        lower_end_moves_by_mean=round(float(dL.mean()), 5), lower_end_moves_by_largest=round(float(dL.max()), 5),
                        upper_end_moves_by_mean=round(float(dU.mean()), 5), upper_end_moves_by_largest=round(float(dU.max()), 5),
                        share_of_runs_where_the_verdict_differs=round(verdict_differs / reps, 4),
                        share_of_runs_where_the_sign_differs=round(sign_differs / reps, 4),
                        under_the_mean_rule="identical in every run")
        print(f"part 3: {key:52s} ties to the first listed: an end of the interval moved in "
              f"{((dL > 1e-12) | (dU > 1e-12)).mean():.3f} of runs, lower by up to {dL.max():.4f}, upper by up to {dU.max():.4f}; "
              f"verdict differs in {verdict_differs / reps:.3f}, sign in {sign_differs / reps:.3f}. Mean rule: identical in every run")
    return out


def main():
    cases = part1()
    ties = part2()
    order = part3()
    json.dump(dict(cases_passed=cases, ties=ties, order_of_the_list_and_the_interval=order),
              open("analysis_cases.json", "w"), indent=1)


if __name__ == "__main__":
    main()

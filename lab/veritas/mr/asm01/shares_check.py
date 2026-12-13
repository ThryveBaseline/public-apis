#!/usr/bin/env python3
"""ASM-01 design check: resampled packs with registered shares.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.

Why this exists. The other lab found that the pack resampling of analysis.py
does not hold the mixture fixed: pack_weights() repeats the units of each
pack drawn and boot() divides by the number of units the resample holds, so
where packs differ in size a stratum's share moves from resample to
resample. Its example: core packs of one and two units scoring 0, extension
packs of one and one scoring 1; the sample's mean is 2/5, and the resamples
give 2/4 and 2/6 as well. analysis.py now has an option that rescales every
resample to the shares the sample fixed, and makes the comparison of recalls
exactly. This script checks that option and measures what it changes.

Usage
  shares_check.py exact [trials=400] [B=30] [seed=20261216]
        boot(..., strata=...) of the module against the same rule written
        out with plain loops in exact fractions, on small random samples
        with packs of unequal size, some with unread units. It counts the
        resamples in which two recalls tie, and how many of those a plain
        comparison of the rescaled floating-point recalls would have got
        wrong. It also lists the participants and the units in another
        order and requires the same answer, and repeats the resamples with
        the module's whole numbers kept in unbounded integers. Output:
        shares_check_exact.json
  shares_check.py run [reps=200] [B=1000] [BL=300] [seed=20261217]
        the interval from resampled packs, as coded and with registered
        shares, from the same resamples: on a layout of the earlier runs
        (packs that differ by one unit) and on one with packs of 6 and 15
        units, with everyone reading and with two of four skipping the
        extension. Worlds with no disturbance only. Output:
        shares_check_run.json

Expected, written before the run of 2026-12-13. With packs of 10 and 11 a
stratum of 21 units holds 20, 21 or 22 in a resample, so its share moves by
a twentieth at most: the ends of the interval should move by less than 0.005
on average and the verdict differ in fewer than one run in fifty. With packs
of 6 and 15 a stratum holds 12, 21 or 30, and the ends should move by several
times as much. The direction of the change in width is not obvious. As coded,
a stratum that drew its small pack twice rests on six units and counts as
twelve; with registered shares it rests on six and counts as twenty-one. So
where the strata have like means, registered shares should give the wider
interval, by a few per cent; where they differ, as with two of four skipping
the extension, the moving shares add spread of their own to the interval as
coded, and either could be the wider.
"""
import itertools
import json
import sys
from fractions import Fraction

import numpy as np

import analysis
import rule_sim2 as old
from rule_sim3 import halves, skip_extension

HALF = Fraction(1, 2)


def plain(X, vendor, prog, strata, w):
    """Registered shares written out. X[f][d][i] is 0, 1 or None; w[i] a whole
    count. Returns (the statistic as a Fraction or None if undefined, the
    number of comparisons of recalls, the number that tied, the number of
    ties a floating-point comparison would have got wrong)."""
    F, n = len(X), len(prog)
    read = [[X[f][0][i] is not None and X[f][1][i] is not None for i in range(n)] for f in range(F)]
    size, got = {}, {}
    for i in range(n):
        size[strata[i]] = size.get(strata[i], 0) + 1
        got[strata[i]] = got.get(strata[i], 0) + w[i]
    ws = [Fraction(w[i] * size[strata[i]], got[strata[i]]) for i in range(n)]
    wf = [w[i] * (size[strata[i]] / got[strata[i]]) for i in range(n)]            # as floating point would have it
    pairs = [(a, b) for a, b in itertools.combinations(range(F), 2) if vendor[a] != vendor[b]]
    rec = [[None if not read[f][i] else Fraction(X[f][0][i] + X[f][1][i], 2) for i in range(n)] for f in range(F)]

    def e(s, wk, i):
        t = sum(X[wk][d1][i] * (1 - X[s][d2][i]) for d1 in range(2) for d2 in range(2))
        return Fraction(t, 4) - HALF * abs(X[s][0][i] - X[s][1][i])

    compared = tied = float_wrong = 0
    choice = {}
    total = Fraction(0)
    for i in range(n):
        if w[i] == 0:
            continue
        el = [(a, b) for a, b in pairs if read[a][i] and read[b][i]]
        if not el:
            return None, compared, tied, float_wrong
        sc = Fraction(0)
        for a, b in el:
            key = (a, b, prog[i])
            if key not in choice:
                tr = [j for j in range(n) if prog[j] != prog[i] and read[a][j] and read[b][j]]
                if sum(w[j] for j in tr) == 0:
                    choice[key] = None
                else:
                    ra, rb = sum(ws[j] * rec[a][j] for j in tr), sum(ws[j] * rec[b][j] for j in tr)
                    fa, fb = sum(wf[j] * float(rec[a][j]) for j in tr), sum(wf[j] * float(rec[b][j]) for j in tr)
                    compared += 1
                    tied += ra == rb
                    float_wrong += (ra == rb) != (fa == fb) or (ra > rb) != (fa > fb)
                    choice[key] = 0 if ra == rb else (1 if ra > rb else -1)
            c = choice[key]
            if c is None:
                return None, compared, tied, float_wrong
            sc += (e(a, b, i) + e(b, a, i)) / 2 if c == 0 else (e(a, b, i) if c > 0 else e(b, a, i))
        total += ws[i] * sc / len(el)
    return total / sum(ws), compared, tied, float_wrong


def random_sample(rng):
    F, P = int(rng.integers(2, 6)), int(rng.integers(2, 4))
    prog, half, pack = [], [], []
    g = 0
    for p in range(P):
        for h in range(2):
            for _ in range(int(rng.integers(2, 4))):
                k = int(rng.integers(1, 6))
                prog += [p] * k
                half += [h] * k
                pack += [g] * k
                g += 1
    prog, half, pack = np.array(prog), np.array(half), np.array(pack)
    n = prog.size
    rate = rng.choice([0.2, 0.5, 0.8], size=(F, 1, 1)) * np.ones((F, 2, n))
    hard = rng.random(n) < 0.4
    X = (rng.random((F, 2, n)) < np.where(hard[None, None, :], 0.5, rate)).astype(float)
    skips = []
    if F > 2 and rng.random() < 0.5:
        skips = list(rng.choice(F, size=int(rng.integers(1, F - 1)), replace=False))
        X = skip_extension(X, half, skips)
    return X, list(range(F)), prog, half, pack, skips


def as_lists(X):
    return [[[None if np.isnan(v) else int(v) for v in X[f][d]] for d in range(2)] for f in range(X.shape[0])]


def exact(a):
    trials = int(a[0]) if a else 400
    B = int(a[1]) if len(a) > 1 else 30
    seed = int(a[2]) if len(a) > 2 else 20261216
    rng = np.random.default_rng(seed)
    worst = worst_order = worst_same = 0.0
    rows = undefined = compared = tied = float_wrong = with_tie = partial = unbounded = 0
    for t in range(trials):
        X, vendor, prog, half, pack, skips = random_sample(rng)
        partial += bool(skips)
        st = analysis.H1(X, vendor, prog, "mean")
        if st.problems():
            continue
        strata = analysis.pack_strata(prog, half)
        W = analysis.pack_weights(rng, prog, pack, B, half)
        est = st.boot(W, strata=strata)
        # the same resamples with the whole numbers kept in Python's own integers, which the module
        # turns to only where 64-bit ones could overflow: the same answer, to the last bit
        keep, analysis.WHOLE_LIMIT = analysis.WHOLE_LIMIT, 0
        est_unbounded = st.boot(W, strata=strata)
        analysis.WHOLE_LIMIT = keep
        assert np.array_equal(est, est_unbounded, equal_nan=True), "the two kinds of whole numbers disagree"
        unbounded += B
        Xl = as_lists(X)
        Wp = analysis.pack_weights(rng, prog, pack, B)
        # packs within program and half; then packs within program, where a resample can be undefined
        for Wx, sx, ex in ((W, strata, est), (Wp, prog, st.boot(Wp, strata=prog))):
            for r in range(B):
                ref, c, ti, fw = plain(Xl, vendor, list(prog), list(sx), [int(v) for v in Wx[r]])
                rows += 1
                compared += c
                tied += ti
                float_wrong += fw
                with_tie += ti > 0
                if ref is None:
                    undefined += 1
                    assert np.isnan(ex[r]), "the module gives a value where the rule is undefined"
                else:
                    assert not np.isnan(ex[r]), "the module is undefined where the rule gives a value"
                    worst = max(worst, abs(float(ref) - ex[r]))
        # another order of the participants and of the units: the same answer
        pf, pu = rng.permutation(len(vendor)), rng.permutation(prog.size)
        st2 = analysis.H1(X[pf][:, :, pu], [vendor[i] for i in pf], prog[pu], "mean")
        est2 = st2.boot(W[:, pu], strata=strata[pu])
        both = ~np.isnan(est)
        assert np.array_equal(np.isnan(est), np.isnan(est2))
        worst_order = max(worst_order, float(np.abs(est[both] - est2[both]).max()) if both.any() else 0.0)
        # where no stratum's size moves (units resampled within the same strata), the option changes nothing
        Wu = analysis.unit_weights(rng, strata, B, np.ones(prog.size, bool))
        e1, e2 = st.boot(Wu), st.boot(Wu, strata=strata)
        assert np.array_equal(np.isnan(e1), np.isnan(e2))
        ok = ~np.isnan(e1)
        worst_same = max(worst_same, float(np.abs(e1[ok] - e2[ok]).max()) if ok.any() else 0.0)
    out = dict(trials=trials, resamples_per_trial=B, seed=seed, trials_with_unread_units=partial, resamples_checked=rows,
               resamples_undefined_in_both=undefined, largest_difference_from_exact_fractions=worst,
               comparisons_of_recalls=compared, comparisons_that_tied=tied, resamples_with_a_tie=with_tie,
               comparisons_a_floating_point_comparison_would_get_wrong=float_wrong,
               resamples_repeated_in_unbounded_integers_with_the_same_answer=unbounded,
               largest_difference_under_another_order=worst_order,
               largest_difference_from_the_default_where_no_stratum_size_moves=worst_same)
    for k, v in out.items():
        print(f"{k}: {v}")
    assert worst < 1e-12 and worst_order < 1e-12 and worst_same < 1e-12
    json.dump(out, open("shares_check_exact.json", "w"), indent=1)


def unequal_packs(prog, half, sizes=(6, 15)):
    """Two packs in each program and half, of the sizes given."""
    pack = np.empty(prog.size, dtype=int)
    g = 0
    for p in np.unique(prog):
        for h in np.unique(half):
            idx = np.where((prog == p) & (half == h))[0]
            assert idx.size == sum(sizes)
            pack[idx[:sizes[0]]] = g
            pack[idx[sizes[0]:]] = g + 1
            g += 2
    return pack


def run(a):
    reps = int(a[0]) if a else 200
    B = int(a[1]) if len(a) > 1 else 1000
    BL = int(a[2]) if len(a) > 2 else 300
    seed = int(a[3]) if len(a) > 3 else 20261217
    F, P, K, n, delta = 4, 2, 11, 84, 0.05
    lead = analysis.LEVELS[0]
    vendor = list(range(F))
    rng = np.random.default_rng(seed)
    out = {}
    for lname, uneq, skips in (("packs of 10 and 11, everyone reads", False, []),
                               ("packs of 10 and 11, two of four skip the extension", False, [2, 3]),
                               ("packs of 6 and 15, everyone reads", True, []),
                               ("packs of 6 and 15, two of four skip the extension", True, [2, 3])):
        for bname, base in old.BASE.items():
            c = dict(moved_L=np.zeros(reps), moved_U=np.zeros(reps), width_coded=np.zeros(reps), width_registered=np.zeros(reps))
            differ = dict(verdict=0, sign=0, headline=0, headline_sign=0)
            decided = dict(coded=0, registered=0)
            sizes = None
            for i in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, base)
                half = halves(prog, pack)
                if uneq:
                    pack = unequal_packs(prog, half)
                sizes = sorted(set(int((pack == g).sum()) for g in np.unique(pack)))
                Xr = skip_extension(X, half, skips) if skips else X
                r = analysis.decide(analysis.H1(Xr, vendor, prog, "mean"), prog, half, pack, rng, delta, B=B, B_pack=B,
                                    B_left_out=BL, also_packs_within_half=True, registered_shares=True)
                cod, reg = r["candidate_packs_resampled_within_half"], r["with_registered_shares"]["packs_within_program_and_half"]
                assert cod["undefined"] == 0 and reg["undefined"] == 0
                c["moved_L"][i], c["moved_U"][i] = abs(cod["interval"][0] - reg["interval"][0]), abs(cod["interval"][1] - reg["interval"][1])
                c["width_coded"][i], c["width_registered"][i] = cod["interval"][1] - cod["interval"][0], reg["interval"][1] - reg["interval"][0]
                for k in differ:
                    differ[k] += cod[k] != reg[k]
                decided["coded"] += cod["headline"] != 0
                decided["registered"] += reg["headline"] != 0
            row = dict(pack_sizes=sizes, mean_move_of_an_end=round(float((c["moved_L"].mean() + c["moved_U"].mean()) / 2), 5),
                       largest_move_of_an_end=round(float(max(c["moved_L"].max(), c["moved_U"].max())), 5),
                       mean_width_as_coded=round(float(c["width_coded"].mean()), 5),
                       mean_width_with_registered_shares=round(float(c["width_registered"].mean()), 5),
                       share_of_runs_where_the_pack_verdict_differs=round(differ["verdict"] / reps, 4),
                       share_of_runs_where_the_pack_sign_differs=round(differ["sign"] / reps, 4),
                       share_of_runs_where_the_headline_differs=round(differ["headline"] / reps, 4),
                       share_of_runs_where_the_headline_sign_differs=round(differ["headline_sign"] / reps, 4),
                       headline_decided_as_coded=round(decided["coded"] / reps, 4),
                       headline_decided_with_registered_shares=round(decided["registered"] / reps, 4))
            out[f"{lname} | {bname}"] = row
            print(f"{lname:52s} {bname:26s} sizes {sizes} ends moved {row['mean_move_of_an_end']:.4f} mean, "
                  f"{row['largest_move_of_an_end']:.4f} at most; width {row['mean_width_as_coded']:.4f} -> "
                  f"{row['mean_width_with_registered_shares']:.4f}; differs: verdict {row['share_of_runs_where_the_pack_verdict_differs']:.3f} "
                  f"sign {row['share_of_runs_where_the_pack_sign_differs']:.3f} headline {row['share_of_runs_where_the_headline_differs']:.3f}",
                  flush=True)
    json.dump(dict(F=F, P=P, n=n, delta=delta, reps=reps, B=B, BL=BL, seed=seed, ties="mean", results=out),
              open("shares_check_run.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == "exact":
        exact(a[1:])
    elif a and a[0] == "run":
        run(a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

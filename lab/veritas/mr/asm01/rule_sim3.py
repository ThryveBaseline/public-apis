#!/usr/bin/env python3
"""ASM-01 design check 3: the checks of section 9.3, run on analysis.py.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. rule_sim2.py and its outputs stay as they were.

Why this exists. The other lab pointed out that the procedure described in
section 9.2 and the procedure rule_sim2.py simulated were not the same
thing: one step existed in the text only. analysis.py now holds the whole
procedure as one module (a draft, not frozen), and this script runs the
earlier worlds through that module and nothing else. Differences from
rule_sim2.py, the first three of them the design's own wording:
  - units are resampled within program AND within core or extension
    (rule_sim2.py: within program only). Packs alternate between core and
    extension inside each program;
  - both levels come from the same resamples, with the label of 9.1;
  - the headline rule is reported under that name (rule_sim2.py: "comp");
  - the rule for a tie in the choice of the stronger member is an argument.
    "first" is what rule_sim2.py did; "mean" is the proposal;
  - a wrong claim about the sign is counted on both sides (see ZERO_BAND).

Usage
  rule_sim3.py same      the module's pieces give the same numbers as
                         rule_sim2.py's on random inputs; and a resample
                         computed by weights equals the same resample
                         written out as data and scored afresh
  rule_sim3.py strata    exact, no sampling: the exact interval for a share
                         when programs differ in their true rates
  rule_sim3.py run F P K ties [delta=0.05] [reps=400] [B=1000] [BL=300] [seed=20261213]
                         K = units per pack; ties = first or mean (see
                         analysis.py). Output: rule_sim3_F{F}_P{P}_K{K}_{ties}.json
  rule_sim3.py table     the saved runs beside rule_sim2.py's, as the tables
                         of section 9.3. Output: rule_sim3_table.json
  rule_sim3.py cover F P K who [reps=400] [B=1000] [BL=300] [seed=20261213]
                         some participants do not read the extension (section
                         9.1, agreed 2026-12-13). who = lastN or firstN: the N
                         participants listed last or first. In the pure-rank
                         world the last listed are the strongest. Each sample
                         is analysed as read and, for reference, as if
                         everyone had read everything. Ties by the mean rule.
                         Each is also given with packs resampled within
                         program and half, a candidate that is not the rule.
                         Output: rule_sim3_cover_F{F}_P{P}_K{K}_{who}.json
"""
import itertools
import json
import math
import sys

import numpy as np

import analysis
import rule_sim2 as old


def halves(prog, pack):
    """Packs alternate between core (0) and extension (1) inside a program."""
    half = np.zeros(prog.size, dtype=int)
    for p in np.unique(prog):
        for j, g in enumerate(np.unique(pack[prog == p])):
            half[pack == g] = j % 2
    return half


def plain_h1(X, vendor, prog, keep=None):
    """Section 9.1 written out with loops, for comparison with the module:
    no weights and nothing taken from analysis.py. A draw that does not exist
    is nan; a participant has read a unit when both draws exist. Ties by the
    mean rule. Returns the unit scores, nan where a score is undefined."""
    F, _, n = X.shape
    read = [[not (math.isnan(X[f, 0, i]) or math.isnan(X[f, 1, i])) for i in range(n)] for f in range(F)]
    progs = sorted(set(int(p) for p in prog))

    def one(s, w, i):
        added = sum(X[w, k, i] * (1 - X[s, l, i]) for k in (0, 1) for l in (0, 1)) / 4
        return added - 0.5 * abs(X[s, 0, i] - X[s, 1, i])

    stronger = {}                      # (a, b, held-out program): +1 a, -1 b, 0 tie, None undefined
    for a in range(F):
        for b in range(a + 1, F):
            if vendor[a] == vendor[b]:
                continue
            for p in progs:
                tr = [j for j in range(n) if prog[j] != p and read[a][j] and read[b][j] and (keep is None or keep[j])]
                if not tr:
                    stronger[(a, b, p)] = None
                    continue
                ca = sum(X[a, 0, j] + X[a, 1, j] for j in tr)
                cb = sum(X[b, 0, j] + X[b, 1, j] for j in tr)
                stronger[(a, b, p)] = 1 if ca > cb else -1 if ca < cb else 0
    out = []
    for i in range(n):
        vals = []
        for a in range(F):
            for b in range(a + 1, F):
                if vendor[a] == vendor[b] or not (read[a][i] and read[b][i]):
                    continue
                s = stronger[(a, b, int(prog[i]))]
                vals.append(float("nan") if s is None else one(a, b, i) if s > 0 else one(b, a, i) if s < 0
                            else (one(a, b, i) + one(b, a, i)) / 2)
        out.append(sum(vals) / len(vals) if vals else float("nan"))
    return np.array(out)


def skip_extension(X, half, who):
    """The participants in who did not read the extension: both draws missing."""
    X = X.copy()
    for f in who:
        X[f][:, half == 1] = np.nan
    return X


def same():
    rng = np.random.default_rng(7)
    worst = 0.0
    for trial in range(200):
        F, P, K = int(rng.integers(2, 7)), int(rng.integers(2, 4)), int(rng.choice((10, 14)))
        base = list(old.BASE.values())[trial % len(old.BASE)]
        X, prog, pack = old.gen(rng, 84, F, P, K, base)
        rec, e = old.parts(X)
        st = analysis.H1(X, list(range(F)), prog, "first")
        keep = pack != int(rng.integers(0, pack.max() + 1))
        for kp in (None, keep):
            worst = max(worst, float(np.abs(st.scores(kp) - old.unit_scores(rec, e, prog, P, kp)).max()))
        W = old.unit_weights(rng, prog, P, 50)
        worst = max(worst, float(np.abs(st.boot(W) - old.boot(W, rec, e, prog, P)).max()))
        d = st.scores()
        for al in analysis.LEVELS:
            a = analysis.nearly_constant(d, -0.1, 0.1, al, analysis.H1.lo, analysis.H1.hi)
            b = old.guard(d, -0.1, 0.1, al, old.LO, old.HI)
            worst = max(worst, abs(a[0] - b[0]), abs(a[1] - b[1]))
    for m, n, al in itertools.product((0, 1, 4, 30, 83), (60, 84), analysis.LEVELS):
        worst = max(worst, abs(analysis.cp_upper(m, n, al) - old.cp_upper(m, n, al)))
    assert (analysis.H1.lo, analysis.H1.hi) == (old.LO, old.HI)
    print(f"same: 200 random worlds; largest difference between the module and rule_sim2.py: {worst:.2e}")
    assert worst < 1e-12
    # A resample, written out as data: each unit repeated as often as it was drawn, and the statistic
    # computed afresh on that. The module's weighted shortcut must give the same number under either rule.
    worst2 = 0.0
    for trial in range(60):
        F, P, K = int(rng.integers(2, 7)), int(rng.integers(2, 4)), int(rng.choice((10, 14)))
        base = list(old.BASE.values())[trial % len(old.BASE)]
        X, prog, pack = old.gen(rng, 84, F, P, K, base)
        _, strata = np.unique(np.stack([prog, halves(prog, pack)]), axis=1, return_inverse=True)
        W = analysis.unit_weights(rng, np.asarray(strata).ravel(), 20, np.ones(84, bool))
        for ties in ("first", "mean"):
            est = analysis.H1(X, list(range(F)), prog, ties).boot(W)
            for b in range(W.shape[0]):
                idx = np.repeat(np.arange(84), W[b].astype(int))
                direct = analysis.H1(X[:, :, idx], list(range(F)), prog[idx], ties).scores().mean()
                worst2 = max(worst2, abs(float(est[b]) - float(direct)))
    print(f"same: 60 worlds x 20 resamples x 2 rules for ties; largest difference between a resample computed by "
          f"weights and the same resample written out as data: {worst2:.2e}")
    assert worst2 < 1e-12
    # Units some participants did not read. Three kinds of gap: whole halves skipped (the case of
    # section 4.5), whole packs missing, and single units missing with a few draws missing alone.
    # The module against plain_h1: the unit scores, where they are undefined, the same reads listed in
    # another order, and each resample by weights against the same resample written out as data.
    rng = np.random.default_rng(8)
    worst3 = worst4 = 0.0
    rows = undefined_rows = undefined_samples = 0
    for trial in range(90):
        F, P, K = int(rng.integers(3, 7)), int(rng.integers(2, 4)), int(rng.choice((10, 14)))
        base = list(old.BASE.values())[trial % len(old.BASE)]
        X, prog, pack = old.gen(rng, 84, F, P, K, base)
        half = halves(prog, pack)
        Xp = X.copy()
        if trial % 3 == 0:
            Xp = skip_extension(X, half, rng.choice(F, size=int(rng.integers(1, F - 1)), replace=False))
        elif trial % 3 == 1:
            for f in range(F):
                for g in rng.choice(int(pack.max()) + 1, size=int(rng.integers(0, 4)), replace=False):
                    Xp[f][:, pack == g] = np.nan
        else:
            gone = rng.random((F, 84)) < (0.15 if trial % 2 else 0.6)
            Xp[np.broadcast_to(gone[:, None, :], Xp.shape)] = np.nan
            Xp[:, 0, :][rng.random((F, 84)) < 0.03] = np.nan
        vendor = list(range(F))
        st = analysis.H1(Xp, vendor, prog, "mean")
        d, ref = st.scores(), plain_h1(Xp, vendor, prog)
        assert np.array_equal(np.isnan(d), np.isnan(ref)) and bool(st.problems()) == bool(np.isnan(ref).any())
        undefined_samples += bool(st.problems())
        if not np.isnan(ref).all():
            worst3 = max(worst3, float(np.nanmax(np.abs(d - ref))))
        order = rng.permutation(F)
        again = analysis.H1(Xp[order], [vendor[f] for f in order], prog, "mean").scores()
        assert np.allclose(d, again, rtol=0, atol=1e-12, equal_nan=True)
        keep = pack != int(rng.integers(0, pack.max() + 1))
        dk, refk = st.scores(keep)[keep], plain_h1(Xp, vendor, prog, keep)[keep]
        assert np.array_equal(np.isnan(dk), np.isnan(refk)) and bool(st.problems(keep)) == bool(np.isnan(refk).any())
        if not np.isnan(refk).all():
            worst3 = max(worst3, float(np.nanmax(np.abs(dk - refk))))
        _, strata = np.unique(np.stack([prog, half]), axis=1, return_inverse=True)
        W = analysis.unit_weights(rng, np.asarray(strata).ravel(), 20, np.ones(84, bool))
        est = st.boot(W)
        core = st.boot(W, part=half == 0)
        for b in range(W.shape[0]):
            idx = np.repeat(np.arange(84), W[b].astype(int))
            direct = plain_h1(Xp[:, :, idx], vendor, prog[idx])
            rows += 1
            if np.isnan(direct).any():
                assert np.isnan(est[b])
                undefined_rows += 1
            else:
                assert not np.isnan(est[b])
                worst4 = max(worst4, abs(float(est[b]) - float(direct.mean())),
                             abs(float(core[b]) - float(direct[half[idx] == 0].mean())))
    print(f"same: 90 samples with unread units ({undefined_samples} of them undefined, and found so by both); largest "
          f"difference between the module's unit scores and section 9.1 written out with loops: {worst3:.2e}")
    print(f"same: {rows} resamples of those samples, {undefined_rows} undefined and found so by both; largest "
          f"difference between a resample by weights and the same resample written out and scored with loops, "
          f"for the pooled figure and for the core: {worst4:.2e}")
    assert worst3 < 1e-12 and worst4 < 1e-12 and undefined_rows > 0 and undefined_samples > 0
    return worst


def strata():
    """A score that is 0 or 1. Units within a program are independent with
    that program's rate; programs differ. Target: the mean rate over units.
    Exact chance that each end of the exact interval is on the wrong side."""
    grid = (0.01, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.97)
    out = {}
    for sizes in ((42, 42), (28, 28, 28)):
        n = sum(sizes)
        for al in analysis.LEVELS:
            iv = [analysis.exact_share_interval(k, n, al) for k in range(n + 1)]
            worst = dict(equal=(0.0, None), unequal=(0.0, None))
            for rates in itertools.product(grid, repeat=len(sizes)):
                f = np.array([1.0])
                for m, r in zip(sizes, rates):
                    f = np.convolve(f, [math.comb(m, j) * r ** j * (1 - r) ** (m - j) for j in range(m + 1)])
                mu = sum(m * r for m, r in zip(sizes, rates)) / n
                miss = max(sum(v for k, v in enumerate(f) if iv[k][1] < mu - 1e-12),
                           sum(v for k, v in enumerate(f) if iv[k][0] > mu + 1e-12))
                kind = "equal" if len(set(rates)) == 1 else "unequal"
                if miss > worst[kind][0]:
                    worst[kind] = (float(miss), rates)
            key = f"{len(sizes)} programs of {sizes[0]} | nominal {al}"
            out[key] = {k: dict(worst_tail=round(v[0], 4), at_rates=v[1]) for k, v in worst.items()}
            print(f"strata: {key}: worst tail with equal rates {worst['equal'][0]:.4f}, "
                  f"with unequal rates {worst['unequal'][0]:.4f} at {worst['unequal'][1]}")
    json.dump(dict(note="exact; no sampling; rates on a grid of ten values per program", results=out),
              open("rule_sim3_strata.json", "w"), indent=1)


RULES = ("unit5", "unit25", "headline")
# In the world with re-run noise only the true value is zero: the two members
# of a pair are exchangeable and every call is disturbed alike. The estimate
# of it from 3,000 samples comes out within 0.001 of zero with either sign,
# and rule_sim2.py let that sign decide which claim counted as wrong, and
# counted "above the floor" only. Here a true value estimated within
# ZERO_BAND of zero is taken as zero, and either claim about the sign is
# then wrong. Every other cell has a true value at least 0.009 from zero.
ZERO_BAND = 0.002


def run(a):
    F, P, K, ties = int(a[0]), int(a[1]), int(a[2]), a[3]
    delta = float(a[4]) if len(a) > 4 else 0.05
    reps = int(a[5]) if len(a) > 5 else 400
    B = int(a[6]) if len(a) > 6 else 1000
    BL = int(a[7]) if len(a) > 7 else 300
    seed = int(a[8]) if len(a) > 8 else 20261213
    n = 84
    lead, check = analysis.LEVELS
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            sc = dict(base, **shock)
            t_n = float(np.mean([analysis.H1(X, list(range(F)), pg, ties).scores().mean()
                                 for X, pg, _ in (old.gen(rng, n, F, P, K, sc) for _ in range(3000))]))
            c = {f"tail_{s}_{al}": 0 for s in ("L", "U") for al in analysis.LEVELS}
            for k in RULES:
                c.update({"sup_" + k: 0, "ref_" + k: 0, "sign_" + k: 0, "below_" + k: 0, "wrong_" + k: 0,
                          "wrong_sign_" + k: 0})
            zero = abs(t_n) < ZERO_BAND
            c.update(label_survives=0, label_5_only=0, vetoed=0)
            packs = 0
            for _ in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, sc)
                r = analysis.decide(analysis.H1(X, list(range(F)), prog, ties), prog, halves(prog, pack), pack,
                                    rng, delta, B=B, B_pack=B, B_left_out=BL)
                packs = r["packs"]
                for al in analysis.LEVELS:
                    c[f"tail_L_{al}"] += r["interval"][al][0] > t_n
                    c[f"tail_U_{al}"] += r["interval"][al][1] < t_n
                got = dict(unit5=(r["unit_verdict"][lead], r["unit_sign"][lead]),
                           unit25=(r["unit_verdict"][check], r["unit_sign"][check]),
                           headline=(r["headline"], r["headline_sign"]))
                for k, (v, s) in got.items():
                    c["sup_" + k] += v == 1
                    c["ref_" + k] += v == -1
                    c["sign_" + k] += s == 1
                    c["below_" + k] += s == -1
                    c["wrong_" + k] += (v == 1 and t_n < delta) or (v == -1 and t_n > delta)
                    c["wrong_sign_" + k] += (s == 1 and (zero or t_n < 0)) or (s == -1 and (zero or t_n > 0))
                c["label_survives"] += r["label"].startswith("survives")
                c["label_5_only"] += r["label"] == "at 5% only"
                c["vetoed"] += r["unit_verdict"][lead] != 0 and r["headline"] == 0
            row = {k: round(v / reps, 3) for k, v in c.items()}
            key = f"{bname} | {sname}"
            out[key] = dict(true_at_n=round(t_n, 4), true_value_taken_as_zero=bool(zero), packs=packs, **row)
            print(f"{key:86s} T={t_n:+.3f} G={packs:2d} tails 5% {row[f'tail_L_{lead}']:.3f}/{row[f'tail_U_{lead}']:.3f}"
                  f" 2.5% {row[f'tail_L_{check}']:.3f}/{row[f'tail_U_{check}']:.3f} | "
                  + " | ".join(f"{k}: sup {row['sup_' + k]:.2f} ref {row['ref_' + k]:.2f} wrong {row['wrong_' + k]:.3f}"
                               f" >0 {row['sign_' + k]:.2f} wrong {row['wrong_sign_' + k]:.3f}" for k in RULES)
                  + f" | vetoed {row['vetoed']:.2f}", flush=True)
    json.dump(dict(F=F, P=P, K=K, ties=ties, n=n, levels=list(analysis.LEVELS), delta=delta, reps=reps, B=B, BL=BL,
                   seed=seed, results=out), open(f"rule_sim3_F{F}_P{P}_K{K}_{ties}.json", "w"), indent=1)


def cover(a):
    F, P, K, who = int(a[0]), int(a[1]), int(a[2]), a[3]
    reps = int(a[4]) if len(a) > 4 else 400
    B = int(a[5]) if len(a) > 5 else 1000
    BL = int(a[6]) if len(a) > 6 else 300
    seed = int(a[7]) if len(a) > 7 else 20261213
    delta, n = 0.05, 84
    k = int(who[-1])
    skips = list(range(F - k, F)) if who.startswith("last") else list(range(k))
    assert who in (f"last{k}", f"first{k}") and 0 < k < F - 1
    lead, check = analysis.LEVELS
    vendor = list(range(F))
    rng = np.random.default_rng(seed)
    out = {}
    for bname, base in old.BASE.items():
        for sname, shock in old.SHOCKS.items():
            sc = dict(base, **shock)
            t = np.zeros((3000, 4))                      # as read: pooled, core, extension; and everyone reading everything
            for i in range(3000):
                X, pg, pk = old.gen(rng, n, F, P, K, sc)
                h = halves(pg, pk)
                d = analysis.H1(skip_extension(X, h, skips), vendor, pg, "mean").scores()
                t[i] = d.mean(), d[h == 0].mean(), d[h == 1].mean(), analysis.H1(X, vendor, pg, "mean").scores().mean()
            t_mix, t_core, t_ext, t_full = (float(x) for x in t.mean(axis=0))
            c = {f"tail_{s}_{al}": 0 for s in ("L", "U") for al in analysis.LEVELS}
            for kind in ("unit5", "unit25", "headline", "headline_wh", "full_unit5", "full_headline", "full_headline_wh"):
                c.update({"sup_" + kind: 0, "ref_" + kind: 0, "sign_" + kind: 0, "below_" + kind: 0, "wrong_" + kind: 0,
                          "wrong_sign_" + kind: 0})
            c.update(vetoed=0, full_vetoed=0, undefined_resamples=0, undefined_pack_resamples=0, undefined_runs=0,
                     pack_interval_is_the_whole_range=0, vetoed_wh=0, full_vetoed_wh=0,
                     core_tail_L=0, core_tail_U=0, ext_tail_L=0, ext_tail_U=0, core_ref=0, core_sup=0, core_sign=0)
            width = np.zeros((reps, 4))                  # interval widths at 5%: as read, core, extension, everyone
            for i in range(reps):
                X, prog, pack = old.gen(rng, n, F, P, K, sc)
                half = halves(prog, pack)
                r = analysis.decide(analysis.H1(skip_extension(X, half, skips), vendor, prog, "mean"), prog, half, pack,
                                    rng, delta, B=B, B_pack=B, B_left_out=BL, also_packs_within_half=True)
                rf = analysis.decide(analysis.H1(X, vendor, prog, "mean"), prog, half, pack, rng, delta, B=B, B_pack=B,
                                     B_left_out=BL, also_packs_within_half=True)
                cand, candf = r["candidate_packs_resampled_within_half"], rf["candidate_packs_resampled_within_half"]
                assert cand["undefined"] == 0 and candf["undefined"] == 0 and rf["pack_resamples_undefined"] == 0
                c["undefined_runs"] += bool(r["undefined"])
                c["undefined_resamples"] += r["undefined_resamples"]
                c["undefined_pack_resamples"] += r["pack_resamples_undefined"]
                c["pack_interval_is_the_whole_range"] += tuple(r["pack_resampled_interval"]) == (analysis.H1.lo, analysis.H1.hi)
                for al in analysis.LEVELS:
                    c[f"tail_L_{al}"] += r["interval"][al][0] > t_mix
                    c[f"tail_U_{al}"] += r["interval"][al][1] < t_mix
                (cl, cu), (el, eu) = r["by_half"]["core"]["interval"], r["by_half"]["extension"]["interval"]
                c["core_tail_L"] += cl > t_core; c["core_tail_U"] += cu < t_core
                c["ext_tail_L"] += el > t_ext; c["ext_tail_U"] += eu < t_ext
                c["core_ref"] += cu < delta; c["core_sup"] += cl > delta; c["core_sign"] += cl > 0
                width[i] = (r["interval"][lead][1] - r["interval"][lead][0], cu - cl, eu - el,
                            rf["interval"][lead][1] - rf["interval"][lead][0])
                got = dict(unit5=(r["unit_verdict"][lead], r["unit_sign"][lead], t_mix),
                           unit25=(r["unit_verdict"][check], r["unit_sign"][check], t_mix),
                           headline=(r["headline"], r["headline_sign"], t_mix),
                           headline_wh=(cand["headline"], cand["headline_sign"], t_mix),
                           full_unit5=(rf["unit_verdict"][lead], rf["unit_sign"][lead], t_full),
                           full_headline=(rf["headline"], rf["headline_sign"], t_full),
                           full_headline_wh=(candf["headline"], candf["headline_sign"], t_full))
                for kind, (v, s, truth) in got.items():
                    zero = abs(truth) < ZERO_BAND
                    c["sup_" + kind] += v == 1
                    c["ref_" + kind] += v == -1
                    c["sign_" + kind] += s == 1
                    c["below_" + kind] += s == -1
                    c["wrong_" + kind] += (v == 1 and truth < delta) or (v == -1 and truth > delta)
                    c["wrong_sign_" + kind] += (s == 1 and (zero or truth < 0)) or (s == -1 and (zero or truth > 0))
                c["vetoed"] += r["unit_verdict"][lead] != 0 and r["headline"] == 0
                c["full_vetoed"] += rf["unit_verdict"][lead] != 0 and rf["headline"] == 0
                c["vetoed_wh"] += r["unit_verdict"][lead] != 0 and cand["headline"] == 0
                c["full_vetoed_wh"] += rf["unit_verdict"][lead] != 0 and candf["headline"] == 0
            counts = ("undefined_resamples", "undefined_pack_resamples")
            row = {kk: round(v / reps, 3) for kk, v in c.items() if kk not in counts}
            key = f"{bname} | {sname}"
            w = width.mean(axis=0)
            out[key] = dict(true_as_read=round(t_mix, 4), true_core=round(t_core, 4), true_extension=round(t_ext, 4),
                            true_if_everyone_read_everything=round(t_full, 4), undefined_resamples=int(c["undefined_resamples"]),
                            share_of_pack_resamples_undefined=round(c["undefined_pack_resamples"] / (reps * B), 4),
                            mean_width_as_read=round(float(w[0]), 4), mean_width_core=round(float(w[1]), 4),
                            mean_width_extension=round(float(w[2]), 4), mean_width_everyone=round(float(w[3]), 4), **row)
            print(f"{key:86s} T read {t_mix:+.3f} core {t_core:+.3f} ext {t_ext:+.3f} all {t_full:+.3f} | tails 5% "
                  f"{row[f'tail_L_{lead}']:.3f}/{row[f'tail_U_{lead}']:.3f} core {row['core_tail_L']:.3f}/{row['core_tail_U']:.3f} "
                  f"ext {row['ext_tail_L']:.3f}/{row['ext_tail_U']:.3f} | headline sup {row['sup_headline']:.2f} ref "
                  f"{row['ref_headline']:.2f} wrong {row['wrong_headline']:.3f} >0 {row['sign_headline']:.2f} | packs within "
                  f"half: sup {row['sup_headline_wh']:.2f} ref {row['ref_headline_wh']:.2f} wrong {row['wrong_headline_wh']:.3f} "
                  f">0 {row['sign_headline_wh']:.2f} | everyone: sup {row['sup_full_headline']:.2f} ref "
                  f"{row['ref_full_headline']:.2f} >0 {row['sign_full_headline']:.2f}; within half: sup "
                  f"{row['sup_full_headline_wh']:.2f} ref {row['ref_full_headline_wh']:.2f} wrong "
                  f"{row['wrong_full_headline_wh']:.3f} | width {w[0]:.3f} vs {w[3]:.3f} | undefined unit resamples "
                  f"{c['undefined_resamples']}, pack resamples {c['undefined_pack_resamples'] / (reps * B):.3f}, whole range in "
                  f"{row['pack_interval_is_the_whole_range']:.2f}", flush=True)
    json.dump(dict(F=F, P=P, K=K, who=who, participants_that_skip_the_extension=skips, ties="mean", n=n,
                   levels=list(analysis.LEVELS), delta=delta, reps=reps, B=B, BL=BL, seed=seed, results=out),
              open(f"rule_sim3_cover_F{F}_P{P}_K{K}_{who}.json", "w"), indent=1)


LAYOUTS = ((4, 2, 10), (6, 3, 10), (4, 2, 14))
POWER = (("null, re-run noise only", "ref", "0.00, refuted"), ("pure rank, nested", "ref", "-0.02, refuted"),
         ("25% family-specific", "sign", "0.04, shown above the floor"),
         ("45% family-specific", "sign", "0.08, shown above the floor"),
         ("70% family-specific", "sup", "0.12, supported"))


def table():
    """Nothing is computed here but maxima over the thirty cells of each
    saved run. 'before' is rule_sim2.py; 'first' and 'mean' are this
    script's runs on the module under each rule for ties."""
    out = {}
    cols = ("before", "first", "mean")
    for F, P, K in LAYOUTS:
        new = {t: json.load(open(f"rule_sim3_F{F}_P{P}_K{K}_{t}.json"))["results"] for t in ("first", "mean")}
        b5 = json.load(open(f"rule_sim2_F{F}_P{P}_K{K}.json"))["results"]
        b25 = json.load(open(f"rule_sim2_F{F}_P{P}_K{K}_a025.json"))["results"]
        assert set(new["first"]) == set(new["mean"]) == set(b5) == set(b25) and len(b5) == 30
        packs = next(iter(new["first"].values()))["packs"]
        name = f"{F} vendors, {P} programs, {packs} packs"
        mx = lambda d, *ks: max(v[k] for v in d.values() for k in ks)

        def row(before, *keys):
            return dict(before=before, **{t: mx(new[t], *keys) for t in new})
        worst = {
            "one end on the wrong side, 5%": row(mx(b5, "guarded_L", "guarded_U"), "tail_L_0.05", "tail_U_0.05"),
            "one end on the wrong side, nominal 2.5%": row(mx(b25, "guarded_L", "guarded_U"), "tail_L_0.025", "tail_U_0.025"),
            "wrong verdict, unit rule at 5%": row(mx(b5, "wrong_unit"), "wrong_unit5"),
            "wrong verdict, unit rule at nominal 2.5%": row(mx(b25, "wrong_unit"), "wrong_unit25"),
            "wrong verdict, headline": row(mx(b5, "wrong_comp"), "wrong_headline"),
        }
        # rule_sim2.py counted one side only (see ZERO_BAND), so it has no comparable figure
        wrong_sign = {k: {t: mx(new[t], "wrong_sign_" + r) for t in new}
                      for k, r in (("unit rule at 5%", "unit5"), ("unit rule at nominal 2.5%", "unit25"), ("headline", "headline"))}
        power = {}
        for world, what, label in POWER:
            k = f"{world} | no shock"
            power[label] = dict(true_value={t: new[t][k]["true_at_n"] for t in new},
                                before=[b5[k][what + "_unit"], b25[k][what + "_unit"], b5[k][what + "_comp"]],
                                **{t: [new[t][k][what + "_unit5"], new[t][k][what + "_unit25"], new[t][k][what + "_headline"]]
                                   for t in new})
        loss = {c: round(float(max(1 - v[c][2] / v[c][0] for v in power.values())), 3) for c in cols}
        vet = {t: [v["vetoed"] for v in new[t].values()] for t in new}
        only5 = {t: [v["label_5_only"] for v in new[t].values()] for t in new}
        out[name] = dict(worst_of_thirty_cells=worst, wrong_sign_worst_of_thirty_cells=wrong_sign, power_no_disturbance=power,
                         largest_share_of_power_lost_to_the_headline_rule=loss,
                         share_of_runs_vetoed={t: dict(smallest=min(v), largest=max(v)) for t, v in vet.items()},
                         share_of_runs_labelled_at_5_only={t: dict(smallest=min(v), largest=max(v)) for t, v in only5.items()})
        print(f"\n{name}")
        for k, v in worst.items():
            print(f"  {k:44s} " + "   ".join(f"{c} {v[c]:.3f}" for c in cols))
        for k, v in wrong_sign.items():
            print(f"  wrong sign, {k:31s} " + "   ".join(f"{t} {v[t]:.3f}" for t in v))
        for k, v in power.items():
            print(f"  {k:30s} " + "   ".join(f"{c} " + " / ".join(f"{x:.2f}" for x in v[c]) for c in cols)
                  + f"   (true value {v['true_value']['first']:+.3f} / {v['true_value']['mean']:+.3f})")
        print("  largest share of power lost to the headline rule, over the five rows: "
              + "   ".join(f"{c} {loss[c]:.2f}" for c in cols))
        for t in new:
            print(f"  {t}: runs vetoed {min(vet[t]):.2f} to {max(vet[t]):.2f};  labelled 'at 5% only' "
                  f"{min(only5[t]):.2f} to {max(only5[t]):.2f}")
    json.dump(dict(note="maxima over thirty cells per layout; 400 runs per cell; power triples are unit rule at 5% / "
                        "unit rule at nominal 2.5% / headline; 'before' is rule_sim2.py, 'first' and 'mean' are the "
                        "module under each rule for ties", results=out), open("rule_sim3_table.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a[0] == "same":
        same()
    elif a[0] == "strata":
        strata()
    elif a[0] == "table":
        table()
    elif a[0] == "cover":
        cover(a[1:])
    else:
        run(a[1:])


if __name__ == "__main__":
    main()

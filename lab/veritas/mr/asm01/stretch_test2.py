#!/usr/bin/env python3
"""ASM-01 design check: the test from the seeded order, for a silent loss that does not line up across the two passes.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft and is not frozen. Nothing here is adopted.

Why this exists. stretch_test.py found that the order drawn by seed lets a
silent loss that follows the clock be seen. Its strong statistic added the
same stretch of both passes, and the only loss simulated struck the same
stretch of both passes. This lab named that as the weak point when it
reported the result (section 37.3): for a loss that strikes different
stretches in the two passes only the per-pass statistic spoke, and it was
weak. Nothing says the two passes of a participant will share a clock.

A statistic that assumes nothing about how the passes line up. For a
participant, over the sixteen stretches of its two passes: the sum of
(expected - observed)^2 / expected over the stretches where observed is
below expected, where observed is the convictions in the stretch and
expected is the stretch's size times the participant's rate of conviction
in that pass. Call it the shortfall. It grows with every stretch that
falls short, wherever it lies, and with a partial loss too. Its
distribution if time does not matter is again the distribution over
re-drawn orders, so the test is exact in the same way. An experiment is
flagged when any participant's p-value is at or under 0.05 / 4.

Worlds, five bases, four participants, one unit to a call, a fresh order
for each pass:
  none      no loss
  aligned   the same stretch of both passes lost, probability 0.20
            (mechanism T of section 35, as in stretch_test.py)
  apart     each stretch of each pass lost on its own, probability 0.05,
            0.10, 0.20
  half      as apart at 0.20, but in a lost stretch each conviction is
            lost with chance one half

    stretch_test2.py run [reps=1000] [R=1000] [B=1000] [seed=20270101] [jobs=4]
        Output: stretch_test2_F4.json. Reads target_check_F4.json.

Expected, written before any run of this script (2026-12-13). S follows
from the definitions; P is a prediction.
  D1 S  No loss: the shortfall test flags at most 65 samples of 1,000 on
        every base.
  D2 P  Apart, 0.20: the shortfall test flags at least 80% of samples on
        every base, and more than the aligned statistic on every base at
        every rate.
  D3 P  Aligned, 0.20: the shortfall test flags at least 90% on every
        base. It gives up nothing where the passes do line up.
  D4 P  Apart, 0.20, on the 45% base: the value with the loss is under
        the margin and the unit rule refutes in more than 5% of samples,
        as it did with the aligned loss.
  D5 P  Over the worlds "apart", of the unit rule's claims that are wrong
        about the value with no loss, at least 80% come from samples the
        shortfall test flagged.
  D6 P  Half, 0.20: the shortfall test flags fewer samples than with the
        whole stretch lost, on every base, and at least 20% on every base.
  What follows, fixed now. If D1, D2 and D3 hold, the shortfall statistic
  takes the place of the aligned one in this lab's candidate, since it
  needs no assumption about the clock. If D2 fails, a loss that does not
  line up stays a named gap in the test. If D6's floor fails, the test is
  said to see total loss only.
"""
import json
import math
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import one_unit_sim as ou  # noqa: E402
import rule_sim2 as old  # noqa: E402
from stretch_test import ALPHA, BASES, STARTS, by_stretch  # noqa: E402

N, F, G, DELTA = ou.N, ou.F, ou.G, ou.DELTA
SIZE = np.diff(np.r_[STARTS, N]).astype(float)


def sample(rng, sc, mech, pi):
    X, prog, _ = old.gen(rng, N, F, ou.P, ou.K, sc)
    win = ou.windows(rng, False)
    f, d = np.arange(F)[:, None, None], np.arange(2)[None, :, None]
    if mech == "aligned":
        X = X * (~(rng.random((F, G)) < pi)[f, win])
    elif mech in ("apart", "half"):
        lost = (rng.random((F, 2, G)) < pi)[f, d, win]
        if mech == "half":
            lost &= rng.random((F, 2, N)) < 0.5
        X = X * (~lost)
    return X, prog, win


def shortfall(counts, rate):
    """counts (..., G) for one pass, rate the participant's rate of conviction in that pass."""
    if rate <= 0:
        return np.zeros(counts.shape[:-1])
    e = SIZE * rate
    return (np.clip(e - counts, 0, None) ** 2 / e).sum(axis=-1)


def test(X, win, rng, R):
    """p-values for each participant: aligned, per pass (F, 2), shortfall."""
    idx = [rng.random((R, N)).argsort(axis=1) for _ in range(2)]
    pa, pp, ps = np.empty(F), np.empty((F, 2)), np.empty(F)
    for f in range(F):
        obs = np.stack([by_stretch(X[f, d], win[f, d]) for d in range(2)])
        sim = np.stack([np.add.reduceat(X[f, d][idx[d]], STARTS, axis=1) for d in range(2)])
        pa[f] = (1 + np.sum((sim[0] + sim[1]).min(axis=1) <= (obs[0] + obs[1]).min())) / (R + 1)
        for d in range(2):
            pp[f, d] = (1 + np.sum(sim[d].min(axis=1) <= obs[d].min())) / (R + 1)
        rate = [X[f, d].mean() for d in range(2)]
        s_obs = shortfall(obs[0], rate[0]) + shortfall(obs[1], rate[1])
        s_sim = shortfall(sim[0], rate[0]) + shortfall(sim[1], rate[1])
        ps[f] = (1 + np.sum(s_sim >= s_obs - 1e-12)) / (R + 1)
    return pa, pp, ps


def world(job):
    w, group, key, sc, mech, pi, none, reps, R, B, seed = job
    rng = np.random.default_rng([seed, w])
    vendor, lead, everything = list(range(F)), analysis.LEVELS[0], np.ones(N, bool)
    vals = [analysis.H1(X, vendor, pg, "mean").scores().mean() for X, pg, _ in (sample(rng, sc, mech, pi) for _ in range(2000))]
    c = dict(flag_aligned=0, flag_per_pass=0, flag_shortfall=0, claims=0, refuted=0, supported=0, wrong_against_no_loss=0, wrong_and_flagged_shortfall=0,
             wrong_and_flagged_aligned=0, claims_in_flagged_shortfall=0)
    for _ in range(reps):
        X, prog, win = sample(rng, sc, mech, pi)
        pa, pp, ps = test(X, win, rng, R)
        fa, fp, fs = bool(pa.min() <= ALPHA / F), bool(pp.min() <= ALPHA / (2 * F)), bool(ps.min() <= ALPHA / F)
        L, U = analysis.unit_intervals(analysis.H1(X, vendor, prog, "mean"), prog, rng, B, everything, (lead,))[lead]
        v = analysis.verdict(L, U, DELTA)
        wrong = bool((v == 1 and none < DELTA) or (v == -1 and none > DELTA))
        c["flag_aligned"] += fa
        c["flag_per_pass"] += fp
        c["flag_shortfall"] += fs
        c["claims"] += v != 0
        c["supported"] += v == 1
        c["refuted"] += v == -1
        c["claims_in_flagged_shortfall"] += bool(v != 0 and fs)
        c["wrong_against_no_loss"] += wrong
        c["wrong_and_flagged_shortfall"] += bool(wrong and fs)
        c["wrong_and_flagged_aligned"] += bool(wrong and fa)
    return w, group, key, dict(value_with_no_loss=none, value_with_loss=round(float(np.mean(vals)), 4),
                               value_standard_error=round(float(np.std(vals, ddof=1) / math.sqrt(len(vals))), 5),
                               samples=reps, **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 1000
    R = int(a[1]) if len(a) > 1 else 1000
    B = int(a[2]) if len(a) > 2 else 1000
    seed = int(a[3]) if len(a) > 3 else 20270101
    jobs = int(a[4]) if len(a) > 4 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    V = json.load(open(os.path.join(here, "target_check_F4.json")))["value_with_no_loss"]
    none = {b: V.get(b + " (part B)", V[b]) for b in BASES}
    todo = [("none", b, "none", 0.0) for b in BASES] + [("aligned", f"{b} | 0.20", "aligned", 0.20) for b in BASES]
    todo += [("apart", f"{b} | {pi:.2f}", "apart", pi) for b in BASES for pi in (0.05, 0.10, 0.20)]
    todo += [("half", f"{b} | 0.20", "half", 0.20) for b in BASES]
    todo = [(w, g, k, dict(old.BASE[k.split(" | ")[0]]), m, pi, none[k.split(" | ")[0]], reps, R, B, seed) for w, (g, k, m, pi) in enumerate(todo)]
    out = {g: {} for g in ("none", "aligned", "apart", "half")}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, g, key, row in sorted(pool.imap_unordered(world, todo)):
            out[g][key] = row
            print(f"{g:8s} {key:36s} value {row['value_with_loss']:+.4f} | flagged: shortfall {row['flag_shortfall']:4d} aligned {row['flag_aligned']:4d}"
                  f" per pass {row['flag_per_pass']:4d} | claims {row['claims']:4d} refuted {row['refuted']:4d} wrong about no loss"
                  f" {row['wrong_against_no_loss']:3d} (in flagged: {row['wrong_and_flagged_shortfall']})", flush=True)
    cap = 0.065 * reps
    ap = out["apart"]
    k45 = "45% family-specific | 0.20"
    wrong = sum(r["wrong_against_no_loss"] for r in ap.values())
    caught = sum(r["wrong_and_flagged_shortfall"] for r in ap.values())
    expected = {
        "D1 S no loss: the shortfall test flags at most 65 of 1,000 on every base": bool(all(r["flag_shortfall"] <= cap for r in out["none"].values())),
        "D2 P apart: shortfall flags at least 80% at 0.20 on every base, and more than the aligned statistic in every world":
            bool(all(r["flag_shortfall"] >= 0.8 * reps for k, r in ap.items() if k.endswith("0.20")) and all(r["flag_shortfall"] > r["flag_aligned"] for r in ap.values())),
        "D3 P aligned, 0.20: shortfall flags at least 90% on every base": bool(all(r["flag_shortfall"] >= 0.9 * reps for r in out["aligned"].values())),
        "D4 P apart, 0.20, 45% base: value with loss under the margin and refuted in more than 5% of samples":
            bool(ap[k45]["value_with_loss"] < DELTA and ap[k45]["refuted"] > 0.05 * reps),
        "D5 P apart: of claims wrong about the value with no loss, at least 80% are in samples the shortfall test flagged": bool(wrong > 0 and caught >= 0.8 * wrong),
        "D6 P half, 0.20: shortfall flags fewer than with the whole stretch lost and at least 20%, on every base":
            bool(all(0.2 * reps <= out["half"][k]["flag_shortfall"] < ap[k]["flag_shortfall"] for k in out["half"])),
    }
    summary = dict(wrong_about_no_loss_apart=wrong, of_which_flagged_shortfall=caught,
                   of_which_flagged_aligned=sum(r["wrong_and_flagged_aligned"] for r in ap.values()))
    print("summary:", json.dumps(summary))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, n=N, stretches=G, delta=DELTA, level=ALPHA, reps=reps, redrawn_orders=R, B=B, seed=seed, value_with_no_loss=none,
                   summary=summary, expectations_written_before_the_run=expected, results=out),
              open(os.path.join(here, "stretch_test2_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)

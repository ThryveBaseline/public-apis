#!/usr/bin/env python3
"""ASM-01 design check: can the seeded order itself show a silent loss that follows the clock?

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft and is not frozen. Nothing here is adopted.

Why this exists. target_check.py showed that a silent loss for a stretch of
the schedule (a participant answers, and convicts nothing) moves the value
of H1 away from the value with no loss, and that under one unit to a call
the unit rule then refutes a complementarity that is there. The other lab's
point (2026-12-13) is that a random order mitigates one kind of dependence
and cannot supply environments that were never sampled. That is accepted.
This asks what the random order CAN supply.

The idea. With one unit to a call, each participant reads the units of each
pass in an order drawn by seed, and the seed knows nothing of the units or
the answers. If the time of a read does not matter, then, given the answers
a participant gave in a pass, every assignment of those answers to places
in the schedule was equally likely. So the number of convictions in each
stretch of the schedule has a known distribution with no assumption about
readers, units or programs: it is the distribution over re-drawn orders. A
stretch with far fewer convictions than re-drawn orders give is evidence
that time mattered. This is a randomisation test (Fisher 1935), and it is
exact because the experiment did the randomising.

The test, per participant. Cut each pass into the eight stretches of
one_unit_sim.py. Two statistics, both "fewest convictions in a stretch":
  aligned    the fewest over the eight stretches of the convictions in that
             stretch of pass 1 plus the same stretch of pass 2. It has power
             when the two passes share a clock, as in the worlds of time
             loss of section 35.
  per pass   the fewest over the eight stretches of one pass. It assumes
             nothing about how the passes line up.
The p-value is the share of 1,000 re-drawn orders (the observed one
counted among them) whose statistic is as small or smaller. An experiment
is flagged when any participant's p-value is at or under 0.05 divided by
the number of tests (4 aligned; 8 per pass).

What it cannot see, by construction: a loss set off by the unit itself, a
participant that fails through a whole pass, and a regime that holds for
the whole experiment (the other lab's example in environment_check.py).
None of these depends on the place in the schedule.

    stretch_test.py run [reps=1000] [R=1000] [B=1000] [seed=20261231] [jobs=4]
        Output: stretch_test_F4.json. Reads target_check_F4.json for the
        value with no loss of each base.

Worlds: five bases (null; pure rank, nested; 25%, 45% and 70%
family-specific) with no loss; with silent loss for a stretch, every
participant, probability 0.05, 0.10, 0.20 (mechanism T of section 35); and
three bases with silent loss unit by unit at 0.20 (mechanism U).

Expected, written before any run of this script (2026-12-13). S follows
from the definitions; P is a prediction.
  R1 S  No loss: each test flags at most 65 samples of 1,000 in every
        world (the level is 5%; the allowance is for sampling).
  R2 S  Unit by unit at 0.20: the same, at most 65 of 1,000.
  R3 P  Loss for a stretch at 0.20: the aligned test flags at least 90% of
        samples on every base; at 0.10 at least 60%.
  R4 P  The per-pass test flags fewer samples than the aligned test in
        every world of loss for a stretch.
  R5 P  Over the worlds of loss for a stretch, of the claims of the unit
        rule that are wrong about the value with no loss, at least 90% come
        from samples the aligned test flagged.
  What follows, fixed now. If R1, R3 and R5 hold, this lab puts to the
  other lab, as an addition to the one-unit candidate and not as a
  decision: the test is run on every participant before any claim, and a
  flagged experiment makes no claim about the value with no loss. If R1
  fails the test is wrong and is withdrawn. If R3 or R5 fails the test is
  too weak to carry that, and silent loss has to be measured another way.
"""
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import one_unit_sim as ou  # noqa: E402
import rule_sim2 as old  # noqa: E402

N, F, G, DELTA = ou.N, ou.F, ou.G, ou.DELTA
STARTS = np.flatnonzero(np.r_[True, np.diff(ou.SLOT) != 0])
BASES = ("null, re-run noise only", "pure rank, nested", "25% family-specific", "45% family-specific", "70% family-specific")
ALPHA = 0.05


def sample(rng, sc, mech, extra):
    """As one_unit_sim.sample for the worlds used here, and it returns the schedule too."""
    X, prog, _ = old.gen(rng, N, F, ou.P, ou.K, sc)
    win = ou.windows(rng, False)
    if extra:
        if mech == "U":
            X = X * (~(rng.random((F, N)) < extra["pi"]))[:, None, :]
        else:
            lost = rng.random((F, G)) < extra["pi"]
            X = X * (~lost[np.arange(F)[:, None, None], win])
    return X, prog, win


def by_stretch(x, win):
    """Convictions in each stretch, for answers x (N,) read at places win (N,)."""
    return np.bincount(win, weights=x, minlength=G)


def test(X, win, rng, R):
    """p-values: aligned (F,), per pass (F, 2)."""
    idx = [rng.random((R, N)).argsort(axis=1) for _ in range(2)]          # re-drawn orders, one set for each pass
    pa, pp = np.empty(F), np.empty((F, 2))
    for f in range(F):
        obs = np.stack([by_stretch(X[f, d], win[f, d]) for d in range(2)])
        sim = np.stack([np.add.reduceat(X[f, d][idx[d]], STARTS, axis=1) for d in range(2)])      # (2, R, G)
        pa[f] = (1 + np.sum((sim[0] + sim[1]).min(axis=1) <= (obs[0] + obs[1]).min())) / (R + 1)
        for d in range(2):
            pp[f, d] = (1 + np.sum(sim[d].min(axis=1) <= obs[d].min())) / (R + 1)
    return pa, pp


def world(job):
    w, group, key, sc, mech, extra, none, reps, R, B, seed = job
    rng = np.random.default_rng([seed, w])
    vendor, lead, everything = list(range(F)), analysis.LEVELS[0], np.ones(N, bool)
    c = dict(flag_aligned=0, flag_per_pass=0, claims=0, wrong_against_no_loss=0, wrong_and_flagged_aligned=0, wrong_and_flagged_per_pass=0,
             claims_not_flagged_aligned=0)
    for _ in range(reps):
        X, prog, win = sample(rng, sc, mech, extra)
        pa, pp = test(X, win, rng, R)
        fa, fp = bool(pa.min() <= ALPHA / F), bool(pp.min() <= ALPHA / (2 * F))
        L, U = analysis.unit_intervals(analysis.H1(X, vendor, prog, "mean"), prog, rng, B, everything, (lead,))[lead]
        v = analysis.verdict(L, U, DELTA)
        wrong = bool((v == 1 and none < DELTA) or (v == -1 and none > DELTA))
        c["flag_aligned"] += fa
        c["flag_per_pass"] += fp
        c["claims"] += v != 0
        c["claims_not_flagged_aligned"] += bool(v != 0 and not fa)
        c["wrong_against_no_loss"] += wrong
        c["wrong_and_flagged_aligned"] += bool(wrong and fa)
        c["wrong_and_flagged_per_pass"] += bool(wrong and fp)
    return w, group, key, dict(value_with_no_loss=none, samples=reps, **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 1000
    R = int(a[1]) if len(a) > 1 else 1000
    B = int(a[2]) if len(a) > 2 else 1000
    seed = int(a[3]) if len(a) > 3 else 20261231
    jobs = int(a[4]) if len(a) > 4 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    V = json.load(open(os.path.join(here, "target_check_F4.json")))["value_with_no_loss"]
    none = {b: V.get(b + " (part B)", V[b]) for b in BASES}
    todo = [("none", b, dict(old.BASE[b]), "T", None, none[b]) for b in BASES]
    todo += [("T", f"{b} | {pi:.2f}", dict(old.BASE[b]), "T", dict(pi=pi), none[b]) for b in BASES for pi in (0.05, 0.10, 0.20)]
    todo += [("U", f"{b} | 0.20", dict(old.BASE[b]), "U", dict(pi=0.20), none[b]) for b in (BASES[0], BASES[1], BASES[3])]
    todo = [(w, g, k, sc, m, e, nv, reps, R, B, seed) for w, (g, k, sc, m, e, nv) in enumerate(todo)]
    out = {g: {} for g in ("none", "T", "U")}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, g, key, row in sorted(pool.imap_unordered(world, todo)):
            out[g][key] = row
            print(f"{g:5s} {key:38s} flagged: aligned {row['flag_aligned']:4d} per pass {row['flag_per_pass']:4d} | claims {row['claims']:4d}"
                  f" wrong about no loss {row['wrong_against_no_loss']:3d} (flagged {row['wrong_and_flagged_aligned']}/{row['wrong_and_flagged_per_pass']})", flush=True)
    T = out["T"]
    cap = 0.065 * reps
    wrongT = sum(r["wrong_against_no_loss"] for r in T.values())
    caughtT = sum(r["wrong_and_flagged_aligned"] for r in T.values())
    expected = {
        "R1 S no loss: each test flags at most 65 of 1,000 in every world": bool(all(max(r["flag_aligned"], r["flag_per_pass"]) <= cap for r in out["none"].values())),
        "R2 S unit by unit at 0.20: each test flags at most 65 of 1,000": bool(all(max(r["flag_aligned"], r["flag_per_pass"]) <= cap for r in out["U"].values())),
        "R3 P loss for a stretch: aligned test flags at least 90% at 0.20 and at least 60% at 0.10, on every base":
            bool(all(r["flag_aligned"] >= 0.9 * reps for k, r in T.items() if k.endswith("0.20"))
                 and all(r["flag_aligned"] >= 0.6 * reps for k, r in T.items() if k.endswith("0.10"))),
        "R4 P the per-pass test flags fewer than the aligned test in every world of loss for a stretch": bool(all(r["flag_per_pass"] < r["flag_aligned"] for r in T.values())),
        "R5 P of the unit rule's claims wrong about the value with no loss, at least 90% are in samples the aligned test flagged":
            bool(wrongT > 0 and caughtT >= 0.9 * wrongT),
    }
    summary = dict(wrong_about_no_loss_in_T=wrongT, of_which_flagged_aligned=caughtT,
                   of_which_flagged_per_pass=sum(r["wrong_and_flagged_per_pass"] for r in T.values()))
    print("summary:", json.dumps(summary))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, n=N, stretches=G, delta=DELTA, level=ALPHA, reps=reps, redrawn_orders=R, B=B, seed=seed, value_with_no_loss=none,
                   summary=summary, expectations_written_before_the_run=expected, results=out),
              open(os.path.join(here, "stretch_test_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)

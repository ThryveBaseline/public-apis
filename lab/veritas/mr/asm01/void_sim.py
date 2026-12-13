#!/usr/bin/env python3
"""ASM-01 design check: void answers with one unit to a call, under the rule for unread units that analysis.py already has.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. analysis.py is a draft and is not frozen. Nothing here is
adopted.

Why this exists. one_unit_sim.py modelled a lost read as an answer of "not
convicted", the case where a loss cannot be seen. Most losses can be seen:
the parser reports a void answer. The other lab asked that the rule for a
missing read be defined before the analysis is reused with one unit to a
call, because the score as coded treats a unit with one read missing as
unread by that participant, which changes the pairs behind the unit.

The module's rule, agreed by both labs for a different purpose (a
participant that reads only part of the sample): a participant has read a
unit when both draws exist; an unread unit is never scored as "not
convicted"; a unit's score is the mean over the pairs that both read it;
where a unit has no such pair the statistic is undefined and the verdict is
"unresolved"; an undefined resample counts at the worst value for each end.
Nothing in it is changed here. What is added is only what happens before it:

  RETRY  A read whose answer is void is sent again once, at the end of its
         pass. If that answer is void too, the read is missing.

Worlds, on three bases of rule_sim2.py, four participants, 84 units, one
unit to a call, a fresh order for each participant and pass:
  time   each stretch of a pass (11 or 10 calls) is void with probability
         0.05, 0.10 or 0.20; so is the stretch at the end of the pass that
         holds the retries. A read is missing when both fail.
  unit   a participant's answer on a unit is void at every attempt, with
         probability 0.005, 0.02 or 0.05 for each participant and unit: a
         failure set off by the unit itself, which no retry cures.
Each sample is decided twice from the same reads: M, missing reads are
missing (the module's rule); Z, missing reads are scored as "not convicted".
Z is here for comparison and is nobody's proposal.

Usage
  void_sim.py run [reps=1000] [B=1000] [seed=20261228] [jobs=4]
        Output: void_sim_F4.json

Expected, written before any run of this script (2026-12-13). S follows from
the definitions; P is a prediction.
  V1 S  unit worlds: the share of samples in which the statistic is
        undefined is 1 - (1 - q)^84, with q = r^4 + 4(1 - r)r^3 the chance
        that fewer than two of four participants read a unit, up to the
        noise of 1,000 samples (four standard errors and 0.005).
  V2 P  M: the unit rule is wrong in at most 5% of samples in every world.
  V3 P  M leaves the target alone: where defined, the true value is within
        0.005 of the same base with no void, in every world. Z does not: in
        the unit worlds with 0.05 it moves the true value by more than 0.005
        on every base.
  V4 P  time worlds at 0.05 and 0.10, on the two bases that make many
        claims (null; pure rank): M makes at least 90% of the claims the
        same base makes with no void.
  V5 P  time world at 0.20: the statistic is undefined in more than 5% of
        samples, so heavy loss mostly ends in "unresolved" and not in error.
  What follows, fixed now. If V2 and V3 hold, this lab adds to the candidate
  of one_unit_sim.py: one retry at the end of the pass; a read still void is
  missing and the module's rule applies unchanged; and a participant is
  admitted at stage 1 only if its share of reads still void after the retry
  is under a bound to be agreed, this lab proposing 1 in 100. If V2 fails,
  the module's rule is not safe for losses that fall read by read, and that
  goes to the other lab before anything else.
"""
import json
import math
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import rule_sim2 as old  # noqa: E402
from one_unit_sim import DELTA, F, G, K, N, P, windows  # noqa: E402

BASES = ("null, re-run noise only", "pure rank, nested", "25% family-specific")
RATES = dict(time=(0.05, 0.10, 0.20), unit=(0.005, 0.02, 0.05))


def sample(rng, sc, mech, rate):
    X, prog, _ = old.gen(rng, N, F, P, K, sc)
    if mech == "time":
        win = windows(rng, False)
        bad = rng.random((F, 2, G)) < rate
        void = bad[np.arange(F)[:, None, None], np.arange(2)[None, :, None], win]
        miss = void & (rng.random((F, 2)) < rate)[:, :, None]          # the stretch of retries fails too
    else:
        miss = np.broadcast_to((rng.random((F, N)) < rate)[:, None, :], (F, 2, N))
    return X, prog, miss


def world(job):
    w, key, base, mech, rate, reps, B, seed = job
    sc = dict(old.BASE[base])
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    lead = analysis.LEVELS[0]
    everything = np.ones(N, bool)
    tb, tm, tz, undefined_truth, missing = [], [], [], 0, 0.0
    for _ in range(3000):
        X, prog, miss = sample(rng, sc, mech, rate)
        missing += miss.mean()
        tb.append(analysis.H1(X, vendor, prog, "mean").scores().mean())
        m = analysis.H1(np.where(miss, np.nan, X), vendor, prog, "mean")
        if m.problems():
            undefined_truth += 1
        else:
            tm.append(m.scores().mean())
        tz.append(analysis.H1(np.where(miss, 0.0, X), vendor, prog, "mean").scores().mean())
    truth = dict(base=float(np.mean(tb)), M=float(np.mean(tm)), Z=float(np.mean(tz)))
    c = {r: dict(claims=0, wrong=0, supported=0, refuted=0) for r in ("M", "Z")}
    undefined = resamples_undefined = 0
    for _ in range(reps):
        X, prog, miss = sample(rng, sc, mech, rate)
        for r, Xr in (("M", np.where(miss, np.nan, X)), ("Z", np.where(miss, 0.0, X))):
            stat = analysis.H1(Xr, vendor, prog, "mean")
            if stat.problems():
                undefined += 1
                continue                              # unresolved: no interval is computed
            more = {}
            L, U = analysis.unit_intervals(stat, prog, rng, B, everything, (lead,), more)[lead]
            if r == "M":
                resamples_undefined += more.get("undefined", 0)
            v = analysis.verdict(L, U, DELTA)
            c[r]["claims"] += v != 0
            c[r]["wrong"] += bool((v == 1 and truth[r] < DELTA) or (v == -1 and truth[r] > DELTA))
            c[r]["supported"] += v == 1
            c[r]["refuted"] += v == -1
    return w, key, dict(base=base, kind=mech, rate=rate, share_of_reads_missing=round(missing / 3000, 5),
                        true_value_with_no_void=round(truth["base"], 4), true_value_M=round(truth["M"], 4), true_value_Z=round(truth["Z"], 4),
                        samples=reps, M_undefined=int(undefined), M_undefined_among_the_3000=int(undefined_truth),
                        M_resamples_undefined=int(resamples_undefined),
                        M={k: int(v) for k, v in c["M"].items()}, Z={k: int(v) for k, v in c["Z"].items()})


def run(a):
    reps = int(a[0]) if a else 1000
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20261228
    jobs = int(a[3]) if len(a) > 3 else 4
    todo = [(f"{b} | {mech} | {rate}", b, mech, rate) for b in BASES for mech in ("time", "unit") for rate in RATES[mech]]
    todo = [(w, key, b, mech, rate, reps, B, seed) for w, (key, b, mech, rate) in enumerate(todo)]
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
    here = os.path.dirname(os.path.abspath(__file__))
    novoid = {}
    p = os.path.join(here, "one_unit_sim_F4.json")
    if os.path.exists(p):
        o = json.load(open(p))["results"]["ordinary"]
        novoid = {b: o[f"{b} | no shock"]["claims"] for b in BASES}
    for key, r in out.items():
        print(f"{key:44s} missing {r['share_of_reads_missing']:.4f} | T none {r['true_value_with_no_void']:+.4f} M {r['true_value_M']:+.4f} "
              f"Z {r['true_value_Z']:+.4f} | M wrong/claims {r['M']['wrong']}/{r['M']['claims']} undefined {r['M_undefined']} | "
              f"Z wrong/claims {r['Z']['wrong']}/{r['Z']['claims']}", flush=True)
    v1 = True
    closed = {}
    for key, r in out.items():
        if r["kind"] == "unit":
            q = r["rate"] ** 4 + 4 * (1 - r["rate"]) * r["rate"] ** 3
            pu = 1 - (1 - q) ** N
            closed[key] = round(pu, 5)
            v1 &= abs(r["M_undefined"] / reps - pu) <= 4 * math.sqrt(pu * (1 - pu) / reps) + 0.005
    expected = {
        "V1 S unit worlds: the share of samples undefined is the closed form, up to noise": bool(v1),
        "V2 P M: wrong in at most 5% of samples in every world": bool(max(r["M"]["wrong"] for r in out.values()) <= 0.05 * reps),
        "V3 P M leaves the target within 0.005 everywhere; Z moves it by more than 0.005 in the unit worlds at 0.05": bool(
            all(abs(r["true_value_M"] - r["true_value_with_no_void"]) <= 0.005 for r in out.values())
            and all(abs(r["true_value_Z"] - r["true_value_with_no_void"]) > 0.005 for r in out.values() if r["kind"] == "unit" and r["rate"] == 0.05)),
        "V4 P time worlds at 0.05 and 0.10, null and pure rank: M makes at least 90% of the claims made with no void": (
            bool(all(r["M"]["claims"] * 1000 >= 0.9 * novoid[r["base"]] * reps for r in out.values()
                     if r["kind"] == "time" and r["rate"] <= 0.10 and r["base"] in BASES[:2])) if novoid else None),
        "V5 P time world at 0.20: undefined in more than 5% of samples, on every base": bool(
            all(r["M_undefined"] > 0.05 * reps for r in out.values() if r["kind"] == "time" and r["rate"] == 0.20)),
    }
    print("closed form:", json.dumps(closed))
    print("claims with no void (one_unit_sim):", json.dumps(novoid))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, P=P, n=N, delta=DELTA, reps=reps, B=B, seed=seed, ties="mean", rule="unit rule only",
                   share_of_samples_undefined_closed_form=closed, claims_with_no_void=novoid,
                   expectations_written_before_the_run=expected, results=out),
              open(os.path.join(here, "void_sim_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)

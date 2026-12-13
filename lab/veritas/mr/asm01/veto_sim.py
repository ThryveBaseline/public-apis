#!/usr/bin/env python3
"""ASM-01 design check: what each veto prevents, and worlds in which a participant loses a whole pack in both reads.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft and is not frozen.

Why this exists. registered_sim.py counted which check withholds a verdict
and found the interval from resampled packs withholding almost nothing by
itself, in the thirty worlds of rule_sim2.py. This lab asked the other lab
whether that interval should stay inside the headline. The other lab
answered with three points (2026-12-13), and this script acts on each.
  1. That the headline claims nothing the unit rule does not bounds wrong
     claims per sample. It does not bound the share of wrong claims among
     the claims that survive. So every rule is reported here with both
     counts: its claims, and the wrong ones among them. The true value is
     itself an estimate from 3,000 samples, and its standard error is given.
  2. From the saved totals alone the wrong claims that the pack interval
     prevents by itself lie between 0 and 3 (four participants) and between
     0 and 2 (six). The exact count needs the joint table: for every verdict
     withheld, which check withheld it and whether the verdict was wrong.
     "run" makes that table for the same thirty worlds, on the same seeded
     streams, and requires every figure it shares with registered_sim.py to
     come out the same.
  3. A world in which the pack interval withholds alone, and rightly: each
     pack is all ones with probability 0.02 and all zeros otherwise, so the
     true mean is 0.02, under the margin of 0.05. In a sample with one pack
     of ones in each program, no single pack left out removes both, and
     resampled packs miss both about one time in ten. The other lab gave
     this for a plain mean, by argument, and did not run it. "witness" runs
     it through decide(), as a plain mean and as a table of two
     participants' reads whose H1 scores are the same numbers. "persistent"
     takes the mechanism to whole worlds: with a given probability a
     participant convicts nothing in a pack in either read. None of the
     thirty worlds has this. Their degraded calls strike one read at a
     time, which the score's allowance for re-run noise absorbs, or strike
     every participant alike, which cancels in a contrast.

Usage
  veto_sim.py witness [B=10000] [seed=20261223]
        Output: veto_sim_witness.json
  veto_sim.py run [F=4] [reps=1000] [B=1000] [BL=300] [seed=20261221] [jobs=4]
        Output: veto_sim_F{F}.json
  veto_sim.py persistent [F=4] [reps=1000] [B=1000] [BL=300] [seed=20261224] [jobs=4]
        Twelve worlds: three bases with every participant losing a pack in
        both reads with probability 0.05, 0.10 or 0.20, and the nested
        world with only its strongest participant doing so.
        Output: veto_sim_persistent_F{F}.json

Expected, written before any run of this script (2026-12-13).
  witness
   W1. One pack of ones in each program: the unit rule supports; no pack
       left out changes that; the pack interval does not support, with
       registered shares or without; the headline is unresolved. The same
       for the table of two participants' reads.
   W2. One pack of ones in all: a pack left out withholds the verdict, for
       the plain mean and for the table of two participants' reads.
   W3. Two packs of ones in one program: as W1 (resampled packs miss both
       with probability 1/16, which is over 5%).
   W4. Three packs of ones, two in one program: the pack interval supports
       and the headline supports. No check in the rule stops this one.
   W3 and W4 are run as a plain mean only. They have no table of two
   participants' reads with these scores: a participant that misses two
   packs of four in a program convicts fewer of its units than the other
   and is not the stronger member there.
  run
   R1. Every figure shared with registered_sim.py is reproduced.
   R2. The exact count of wrong claims prevented by the pack interval alone
       lies within the other lab's bounds in every world; summed, within 0
       to 3 for four participants and 0 to 2 for six. This lab's guess: at
       most one in each.
  persistent
   P1. The unit rule's wrong claims exceed its nominal 5% of samples in at
       least one of the twelve worlds: units of a lost pack move together
       and the unit rule resamples them one by one.
   P2. In at least one world the pack interval alone withholds a wrong
       verdict in at least 5 samples of 1,000.
   P3. The headline's wrong claims stay at or under 5% of samples in every
       one of the twelve.
  What follows, fixed now. If P2 holds, this lab's suggestion to report the
  pack interval beside the headline and not inside it is withdrawn. If in no
  world the interval alone withholds a wrong verdict in 5 samples of 1,000,
  the suggestion goes back to the other lab with these counts.
"""
import json
import math
import multiprocessing
import os
import sys

import numpy as np

import analysis
import rule_sim2 as old

N, P, K, DELTA = 84, 2, 11, 0.05
ZERO_BAND = 0.002
RULES = ("unit", "headline", "without_pack_interval")
CAUSES = ("a_pack_left_out_alone", "both", "the_pack_interval_alone")


def sample(rng, F, sc, extra):
    X, prog, pack = old.gen(rng, N, F, P, K, sc)
    if extra:
        lost = rng.random((F, int(pack.max()) + 1)) < extra["pi"]
        if extra["who"] == "strongest":
            lost[:-1] = False                      # in the nested world the participant listed last is the strongest
        X = X * (~lost[:, pack])[:, None, :]
    return X, prog, pack


def world(job):
    w, key, sc, extra, F, reps, B, BL, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    lead = analysis.LEVELS[0]
    vals = [analysis.H1(X, vendor, pg, "mean").scores().mean()
            for X, pg, _ in (sample(rng, F, sc, extra) for _ in range(3000))]
    truth = float(np.mean(vals))
    se = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    wrong = lambda v: bool((v == 1 and truth < DELTA) or (v == -1 and truth > DELTA))
    c = {}
    for k in RULES:
        c.update({f"claims_{k}": 0, f"wrong_{k}": 0, f"supported_{k}": 0, f"refuted_{k}": 0})
    for k in CAUSES:
        c.update({f"withheld_by_{k}": 0, f"withheld_wrong_by_{k}": 0})
    c.update(headlines_differ=0)
    for _ in range(reps):
        X, prog, pack = sample(rng, F, sc, extra)
        r = analysis.decide(analysis.H1(X, vendor, prog, "mean"), prog, np.zeros(N, dtype=int), pack, rng, DELTA,
                            B=B, B_pack=B, B_left_out=BL, registered_shares=True)
        reg = r["with_registered_shares"]["packs_within_program"]
        uv = r["unit_verdict"][lead]
        left_out = bool(r["packs_left_out_that_change_the_verdict"])
        interval = reg["verdict"] != uv
        head = uv if not (left_out or interval) else 0
        assert head == reg["headline"]
        got = dict(unit=uv, headline=head, without_pack_interval=0 if left_out else uv)
        for k, v in got.items():
            c[f"claims_{k}"] += v != 0
            c[f"wrong_{k}"] += wrong(v)
            c[f"supported_{k}"] += v == 1
            c[f"refuted_{k}"] += v == -1
        if uv != 0 and head == 0:
            cause = CAUSES[0] if not interval else (CAUSES[1] if left_out else CAUSES[2])
            c[f"withheld_by_{cause}"] += 1
            c[f"withheld_wrong_by_{cause}"] += wrong(uv)
        c["headlines_differ"] += r["headline"] != reg["headline"]
    return w, key, dict(true_value=round(truth, 4), true_value_standard_error=round(se, 5),
                        true_value_taken_as_zero=bool(abs(truth) < ZERO_BAND), samples=reps,
                        **{k: int(v) for k, v in c.items()})


def bounds(row):
    """The other lab's bounds on the wrong claims the pack interval prevents by itself, from totals alone."""
    k = row["withheld_by_the_pack_interval_alone"]
    e = row["wrong_unit"] - row["wrong_headline"]
    o = row["withheld_by_a_pack_left_out_alone"] + row["withheld_by_both"]
    return max(0, e - o), min(k, e)


def go(todo, jobs):
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
    for key, r in out.items():
        print(f"{key:88s} T={r['true_value']:+.4f} (se {r['true_value_standard_error']:.4f}) | wrong/claims: unit "
              f"{r['wrong_unit']}/{r['claims_unit']} without the pack interval {r['wrong_without_pack_interval']}/"
              f"{r['claims_without_pack_interval']} headline {r['wrong_headline']}/{r['claims_headline']} | withheld "
              f"(wrong among them): left out alone {r['withheld_by_a_pack_left_out_alone']} "
              f"({r['withheld_wrong_by_a_pack_left_out_alone']}), both {r['withheld_by_both']} ({r['withheld_wrong_by_both']}), "
              f"interval alone {r['withheld_by_the_pack_interval_alone']} ({r['withheld_wrong_by_the_pack_interval_alone']})",
              flush=True)
    return out


def args(a, seed):
    F = int(a[0]) if a else 4
    reps = int(a[1]) if len(a) > 1 else 1000
    B = int(a[2]) if len(a) > 2 else 1000
    BL = int(a[3]) if len(a) > 3 else 300
    seed = int(a[4]) if len(a) > 4 else seed
    jobs = int(a[5]) if len(a) > 5 else 4
    return F, reps, B, BL, seed, jobs


def totals(out):
    keys = [k for k in next(iter(out.values())) if k.startswith(("claims_", "wrong_", "withheld_"))]
    return {k: sum(r[k] for r in out.values()) for k in keys}


def run(a):
    F, reps, B, BL, seed, jobs = args(a, 20261221)
    todo = [(w, f"{b} | {s}", dict(old.BASE[b], **old.SHOCKS[s]), None, F, reps, B, BL, seed)
            for w, (b, s) in enumerate((b, s) for b in old.BASE for s in old.SHOCKS)]
    out = go(todo, jobs)
    same = None
    saved = f"registered_sim_F{F}.json"
    if os.path.exists(saved):
        j = json.load(open(saved))
        if (j["reps"], j["B"], j["BL"], j["seed"]) == (reps, B, BL, seed):
            pairs = (("true_value", "true_value", 1), ("wrong_unit", "wrong_unit", reps),
                     ("wrong_headline_registered", "wrong_headline", reps),
                     ("supported_headline_registered", "supported_headline", reps),
                     ("refuted_headline_registered", "refuted_headline", reps),
                     ("unit_verdicts", "claims_unit", reps),
                     ("withheld_by_a_pack_left_out_alone", "withheld_by_a_pack_left_out_alone", reps),
                     ("withheld_by_both", "withheld_by_both", reps),
                     ("withheld_by_the_pack_interval_alone", "withheld_by_the_pack_interval_alone", reps))
            same = all(abs(j["results"][key][x] * m - out[key][y]) < 1e-6 for key in out for x, y, m in pairs)
    b = {key: bounds(r) for key, r in out.items()}
    exact = {key: r["withheld_wrong_by_the_pack_interval_alone"] for key, r in out.items()}
    inside = all(b[key][0] <= exact[key] <= b[key][1] for key in out)
    summed = [sum(x[0] for x in b.values()), sum(x[1] for x in b.values())]
    said = {4: [0, 3], 6: [0, 2]}.get(F)
    expected = {
        "R1 every figure shared with registered_sim.py is reproduced": same,
        "R2 the exact count lies within the other lab's bounds in every world": bool(inside),
        "R2 the bounds summed over worlds are the other lab's": None if said is None else bool(summed == said),
        "R2 this lab's guess, at most one": bool(sum(exact.values()) <= 1),
    }
    t = totals(out)
    print("totals:", json.dumps(t))
    print("bounds summed:", summed, "| exact:", sum(exact.values()))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, P=P, K=K, n=N, delta=DELTA, reps=reps, B=B, BL=BL, seed=seed, ties="mean", halves="none",
                   shares="registered", totals=t, bounds_summed_over_worlds=summed,
                   wrong_claims_prevented_by_the_pack_interval_alone=sum(exact.values()),
                   expectations_written_before_the_run=expected, results=out),
              open(f"veto_sim_F{F}.json", "w"), indent=1)


PERSISTENT = [(b, pi, "all") for b in ("null, re-run noise only", "pure rank, nested", "25% family-specific")
              for pi in (0.05, 0.10, 0.20)] + [("pure rank, nested", pi, "strongest") for pi in (0.05, 0.10, 0.20)]


def persistent(a):
    F, reps, B, BL, seed, jobs = args(a, 20261224)
    name = {"all": "every participant", "strongest": "the strongest participant only"}
    todo = [(w, f"{b} | {name[who]} loses a pack in both reads with probability {pi:.2f}", dict(old.BASE[b]),
             dict(pi=pi, who=who), F, reps, B, BL, seed) for w, (b, pi, who) in enumerate(PERSISTENT)]
    out = go(todo, jobs)
    share = lambda k: max(r[k] / reps for r in out.values())
    most = max(r["withheld_wrong_by_the_pack_interval_alone"] for r in out.values())
    expected = {
        "P1 the unit rule's wrong claims exceed 5% of samples in at least one world": bool(share("wrong_unit") > 0.05),
        "P2 in at least one world the pack interval alone withholds a wrong verdict in at least 5 samples of 1,000":
            bool(most * 1000 >= 5 * reps),
        "P3 the headline's wrong claims stay at or under 5% of samples in every world": bool(share("wrong_headline") <= 0.05),
    }
    t = totals(out)
    print("totals:", json.dumps(t))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, P=P, K=K, n=N, delta=DELTA, reps=reps, B=B, BL=BL, seed=seed, ties="mean", halves="none",
                   shares="registered", totals=t, most_wrong_verdicts_withheld_by_the_pack_interval_alone_in_a_world=most,
                   suggestion_to_move_the_pack_interval_out_of_the_headline="withdrawn" if expected[
                       "P2 in at least one world the pack interval alone withholds a wrong verdict in at least 5 samples of 1,000"]
                   else "goes back to the other lab with these counts",
                   expectations_written_before_the_run=expected, results=out),
              open(f"veto_sim_persistent_F{F}.json", "w"), indent=1)


def witness(a):
    B = int(a[0]) if a else 10000
    seed = int(a[1]) if len(a) > 1 else 20261223
    prog, pack = old.layout(N, P, K)
    packs = {p: [int(g) for g in np.unique(pack[prog == p])] for p in (0, 1)}
    sizes = {int(g): int((pack == g).sum()) for g in np.unique(pack)}
    assert [sizes[g] for g in packs[0]] == [11, 11, 10, 10] and [sizes[g] for g in packs[1]] == [11, 11, 10, 10]
    cases = {
        "W1 one pack of ones in each program": [packs[0][0], packs[1][0]],
        "W2 one pack of ones in all": [packs[0][0]],
        "W3 two packs of ones in one program": [packs[0][0], packs[0][1]],
        "W4 three packs of ones, two in one program": [packs[0][0], packs[0][1], packs[1][0]],
    }
    lead = analysis.LEVELS[0]
    out = {}

    def one(stat, rng):
        r = analysis.decide(stat, prog, np.zeros(N, dtype=int), pack, rng, DELTA, B=B, B_pack=B, B_left_out=B,
                            registered_shares=True)
        reg = r["with_registered_shares"]["packs_within_program"]
        return dict(estimate=round(r["estimate"], 4), unit_interval=[round(x, 4) for x in r["interval"][lead]],
                    unit_verdict=analysis.VERDICT[r["unit_verdict"][lead]],
                    packs_left_out_that_change_the_verdict=len(r["packs_left_out_that_change_the_verdict"]),
                    pack_interval_as_coded=[round(x, 4) for x in r["pack_resampled_interval"]],
                    pack_verdict_as_coded=analysis.VERDICT[r["pack_resampled_verdict"]],
                    pack_interval_registered=[round(x, 4) for x in reg["interval"]],
                    pack_verdict_registered=analysis.VERDICT[reg["verdict"]],
                    headline_as_coded=analysis.VERDICT[r["headline"]], headline_registered=analysis.VERDICT[reg["headline"]])

    for i, (name, ones) in enumerate(cases.items()):
        y = np.isin(pack, ones).astype(float)
        row = dict(packs_of_ones=len(ones), plain_mean=one(analysis.Fixed(y, 0.0, 1.0), np.random.default_rng([seed, i, 0])))
        # the same numbers as H1 scores: s convicts everything except the packs of ones, w convicts those packs only
        X = np.stack([np.stack([1 - y, 1 - y]), np.stack([y, y])])
        h = analysis.H1(X, [0, 1], prog, "mean")
        if i < 2:
            assert np.array_equal(h.scores(), y)
            row["two_participants"] = one(h, np.random.default_rng([seed, i, 1]))
        else:
            assert not np.array_equal(h.scores(), y)          # see the note under W4 in the docstring
        out[name] = row
        for k in ("plain_mean", "two_participants"):
            if k not in row:
                continue
            v = row[k]
            print(f"{name:44s} {k:16s} estimate {v['estimate']:.3f} unit {v['unit_interval']} {v['unit_verdict']:10s} | packs left out "
                  f"that change it {v['packs_left_out_that_change_the_verdict']} | pack interval {v['pack_interval_registered']} "
                  f"{v['pack_verdict_registered']:10s} | headline {v['headline_registered']}", flush=True)
    n42, p11 = 42, 11 / 42
    exact = dict(chance_that_resampled_packs_miss_both_W1=0.75 ** 8, chance_that_resampled_packs_miss_both_W3=0.5 ** 4,
                 chance_of_three_or_fewer_ones_among_42_draws_with_one_pack_left_out=float(
                     sum(math.comb(n42, k) * p11 ** k * (1 - p11) ** (n42 - k) for k in range(4))),
                 lower_end_then_at_least=4 / 73)
    g = lambda name, k, f: out[name][k][f]
    both = ("plain_mean", "two_participants")
    alone = lambda name, k: (g(name, k, "unit_verdict") == "supported" and g(name, k, "packs_left_out_that_change_the_verdict") == 0
                             and g(name, k, "pack_verdict_registered") != "supported"
                             and g(name, k, "pack_verdict_as_coded") != "supported"
                             and g(name, k, "headline_registered") == "unresolved")
    names = list(cases)
    expected = {
        "W1 withheld by the pack interval alone, plain mean and two participants": all(alone(names[0], k) for k in both),
        "W2 a pack left out withholds": all(g(names[1], k, "unit_verdict") == "supported"
                                           and g(names[1], k, "packs_left_out_that_change_the_verdict") > 0
                                           and g(names[1], k, "headline_registered") == "unresolved" for k in both),
        "W3 as W1, plain mean": alone(names[2], "plain_mean"),
        "W4 nothing stops it: the headline supports, plain mean": g(names[3], "plain_mean", "headline_registered") == "supported",
    }
    print("exact:", json.dumps(exact))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(n=N, P=P, K=K, delta=DELTA, B=B, seed=seed, true_mean_of_the_world=0.02, exact=exact,
                   expectations_written_before_the_run=expected, results=out), open("veto_sim_witness.json", "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] in ("witness", "run", "persistent"):
        dict(witness=witness, run=run, persistent=persistent)[a[0]](a[1:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()

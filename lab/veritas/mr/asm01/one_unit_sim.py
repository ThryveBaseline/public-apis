#!/usr/bin/env python3
"""ASM-01 design check: with one unit to a call, does the unit rule need the pack checks at all?

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft and is not frozen. Nothing here is adopted.

Why this exists. The headline of section 9.2 lets the unit rule speak only
when no pack left out changes its verdict and the interval from resampled
packs agrees. veto_sim.py showed why: when a participant convicts nothing in
a whole pack in both reads, the units of that pack move together, the unit
rule resamples them one by one, and it was wrong in up to 140 samples of
1,000. It also showed the price. In the thirty ordinary worlds the pack
checks withheld four claims in ten, nearly all of them right.

Section 32 found a different fault in packs (the units of a pack give away
the reference), and one way out is one unit to a call. With one unit to a
call there is no pack. A failure of a call loses one read of one unit. A
failure that lasts for a stretch of the schedule loses the reads that fall
in the stretch. If each participant's order is drawn anew for each of its
two passes, the units in a bad stretch of the first pass are not the units
in a bad stretch of the second. A loss of one read is what the score of H1
already allows for (it takes off half where the stronger member's two draws
differ). So the guess to test: with one unit to a call and a fresh order for
each pass, the unit rule alone is safe in the worlds where packs made it
unsafe, and the claims the pack checks withheld come back.

The other lab's caution (2026-12-13) is taken as the thing to test and not
as answered: a different grouping changes the dependence and does not make a
repeated loss impossible; a failure set off by the unit itself, or by the
hour, can persist through any regrouping.

The schedule. For each participant and each pass, the 84 units in an order
drawn by seed, cut into eight stretches of 11 or 10 calls ("windows"), the
same number of reads that a pack holds. A window is only a stretch of time;
no reader sees one.

Worlds, each on the bases of rule_sim2.py, four participants:
  ordinary   the five shocks of rule_sim2.py, striking windows where they
             struck packs. "Degraded for everyone" strikes the same window of
             time for every participant in both passes; under a fresh order
             for each participant and pass the units in it differ.
  T  time    the twelve worlds of veto_sim.py "persistent": with the given
             probability a participant convicts nothing in a window, the
             same window of BOTH passes (the worst case for time: the same
             hour fails twice). Fresh order for each pass.
  U  unit    with the same probability a participant convicts nothing on a
             unit in either read, unit by unit: a failure set off by the
             unit itself. The same share of reads is lost as in T and as in
             the pack worlds.
  C  control as T, but each participant keeps ONE order for both passes, so
             the same units fall in the lost window twice. This is the pack
             design again, with packs that cross programs. It is here to
             show the simulation can see the failure.

Only the unit rule is computed (section 9.2's interval over units, at the
lead level). Nothing is left out and no window is resampled: the other lab
pointed out that with one read of a unit removed the score as coded treats
the unit as unread by that participant, so a rule for leaving a window out
would have to be written first. None is written here.

Usage
  one_unit_sim.py run [reps=1000] [B=1000] [seed=20261227] [jobs=4]
        Output: one_unit_sim_F4.json. Reads veto_sim_F4.json and
        veto_sim_persistent_F4.json, if present, to set the pack design's
        counts beside these.

Expected, written before any run of this script (2026-12-13). S follows from
the definitions; P is a prediction.
  O1 S  In the six worlds with no shock a window does nothing, so the unit
        rule's claims are the pack design's unit-rule claims up to the seed:
        within 70 of 1,000 in each.
  O2 P  Ordinary worlds: the unit rule is wrong in at most 5% of samples in
        every one of the thirty, and in under 1% of the 30,000 in all.
  O3 P  T: wrong in at most 5% of samples in every one of the twelve.
  O4 P  U: wrong in at most 5% of samples in every one of the twelve.
  O5 P  C: wrong in more than 5% of samples in at least one of the twelve.
  O6 P  T: over the twelve worlds the unit rule makes at least twice the
        claims that the pack design's headline made in its twelve (2,337),
        with fewer wrong ones than the pack design's unit rule (527).
  What follows, fixed now. If O3, O4 and O5 hold, this lab puts to the other
  lab, as a candidate for the one-unit design and not as a decision: the
  unit rule as the headline, with each participant's order drawn anew for
  each pass, and no window check. If O3 or O4 fails, one unit to a call
  needs a check of its own, and the rule for a missing read comes first.
  If O5 fails the simulation cannot see the failure it is about, and
  nothing is concluded from O3 and O4.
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
from veto_sim import PERSISTENT  # noqa: E402

N, P, K, DELTA, F = 84, 2, 11, 0.05, 4
SLOT = np.concatenate([np.full(len(x), g) for g, x in enumerate(np.array_split(np.arange(N), 8))])   # window of each call
G = int(SLOT.max()) + 1


def windows(rng, one_order):
    """win[f, d, u]: the window in which participant f reads unit u in pass d."""
    win = np.empty((F, 2, N), dtype=int)
    for f in range(F):
        for d in range(2):
            if d == 1 and one_order:
                win[f, 1] = win[f, 0]
            else:
                win[f, d, rng.permutation(N)] = SLOT
    return win


def sample(rng, sc, mech, extra):
    X, prog, _ = old.gen(rng, N, F, P, K, {k: v for k, v in sc.items() if k not in ("call", "common")})
    win = windows(rng, mech == "C")
    fd = np.arange(F)[:, None, None], np.arange(2)[None, :, None]
    if sc.get("call"):
        pi, surv = sc["call"]
        bad = rng.random((F, 2, G)) < pi
        X = X * np.where(bad[fd[0], fd[1], win], rng.random((F, 2, N)) < surv, 1.0)
    if sc.get("common"):
        pi, surv = sc["common"]
        bad = rng.random(G) < pi
        X = X * np.where(bad[win], rng.random((F, 2, N)) < surv, 1.0)
    if extra:
        if mech == "U":
            lost = rng.random((F, N)) < extra["pi"]
            if extra["who"] == "strongest":
                lost[:-1] = False
            X = X * (~lost)[:, None, :]
        else:
            lost = rng.random((F, G)) < extra["pi"]
            if extra["who"] == "strongest":
                lost[:-1] = False                  # in the nested world the participant listed last is the strongest
            X = X * (~lost[fd[0], win])
    return X, prog


def world(job):
    w, group, key, sc, mech, extra, reps, B, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    lead = analysis.LEVELS[0]
    everything = np.ones(N, bool)
    vals = [analysis.H1(X, vendor, pg, "mean").scores().mean() for X, pg in (sample(rng, sc, mech, extra) for _ in range(3000))]
    truth = float(np.mean(vals))
    se = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    c = dict(claims=0, wrong=0, supported=0, refuted=0)
    for _ in range(reps):
        X, prog = sample(rng, sc, mech, extra)
        stat = analysis.H1(X, vendor, prog, "mean")
        L, U = analysis.unit_intervals(stat, prog, rng, B, everything, (lead,))[lead]
        v = analysis.verdict(L, U, DELTA)
        c["claims"] += v != 0
        c["wrong"] += bool((v == 1 and truth < DELTA) or (v == -1 and truth > DELTA))
        c["supported"] += v == 1
        c["refuted"] += v == -1
    return w, group, key, dict(true_value=round(truth, 4), true_value_standard_error=round(se, 5),
                               true_value_within_two_standard_errors_of_the_margin=bool(abs(truth - DELTA) < 2 * se),
                               samples=reps, **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 1000
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20261227
    jobs = int(a[3]) if len(a) > 3 else 4
    name = {"all": "every participant", "strongest": "the strongest participant only"}
    todo = [("ordinary", f"{b} | {s}", dict(old.BASE[b], **old.SHOCKS[s]), "T", None) for b in old.BASE for s in old.SHOCKS]
    for mech in ("T", "U", "C"):
        todo += [(mech, f"{b} | {name[who]} | {pi:.2f}", dict(old.BASE[b]), mech, dict(pi=pi, who=who)) for b, pi, who in PERSISTENT]
    todo = [(w, g, k, sc, m, e, reps, B, seed) for w, (g, k, sc, m, e) in enumerate(todo)]
    out = {g: {} for g in ("ordinary", "T", "U", "C")}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, g, key, row in sorted(pool.imap_unordered(world, todo)):
            out[g][key] = row
    here = os.path.dirname(os.path.abspath(__file__))
    packs = {}
    for g, f in (("ordinary", "veto_sim_F4.json"), ("persistent", "veto_sim_persistent_F4.json")):
        p = os.path.join(here, f)
        if os.path.exists(p):
            packs[g] = json.load(open(p))
    beside = {}
    if "persistent" in packs:
        rows = list(packs["persistent"]["results"].values())
        assert len(rows) == len(PERSISTENT)
        for mech in ("T", "U", "C"):
            for (key, r), pr in zip(out[mech].items(), rows):
                r["pack_design_same_world"] = dict(true_value=pr["true_value"], unit=[pr["wrong_unit"], pr["claims_unit"]],
                                                   headline=[pr["wrong_headline"], pr["claims_headline"]])
        beside["persistent"] = {k: packs["persistent"]["totals"][k] for k in ("claims_unit", "wrong_unit", "claims_headline", "wrong_headline")}
    if "ordinary" in packs:
        for key, r in out["ordinary"].items():
            pr = packs["ordinary"]["results"][key]
            r["pack_design_same_world"] = dict(true_value=pr["true_value"], unit=[pr["wrong_unit"], pr["claims_unit"]],
                                               headline=[pr["wrong_headline"], pr["claims_headline"]])
        beside["ordinary"] = {k: packs["ordinary"]["totals"][k] for k in ("claims_unit", "wrong_unit", "claims_headline", "wrong_headline")}
    tot = {g: dict(claims=sum(r["claims"] for r in rows.values()), wrong=sum(r["wrong"] for r in rows.values()),
                   most_wrong_in_a_world=max(r["wrong"] for r in rows.values()), worlds=len(rows)) for g, rows in out.items()}
    for g, rows in out.items():
        for key, r in rows.items():
            pk = r.get("pack_design_same_world")
            print(f"{g:9s} {key:86s} T={r['true_value']:+.4f} | unit rule wrong/claims {r['wrong']}/{r['claims']}"
                  + (f" | packs: unit {pk['unit'][0]}/{pk['unit'][1]} headline {pk['headline'][0]}/{pk['headline'][1]}" if pk else ""), flush=True)
    share = lambda g: tot[g]["most_wrong_in_a_world"] / reps
    o1 = None
    if "ordinary" in packs:
        o1 = all(abs(r["claims"] - r["pack_design_same_world"]["unit"][1]) * 1000 <= 70 * reps
                 for key, r in out["ordinary"].items() if key.endswith("| no shock"))
    o6 = None
    if "persistent" in beside:
        o6 = bool(tot["T"]["claims"] >= 2 * beside["persistent"]["claims_headline"] and tot["T"]["wrong"] < beside["persistent"]["wrong_unit"])
    expected = {
        "O1 S no shock: the unit rule's claims are the pack design's within 70 of 1,000": o1,
        "O2 P ordinary: wrong in at most 5% of samples in every world and under 1% in all": bool(share("ordinary") <= 0.05 and tot["ordinary"]["wrong"] < 0.01 * reps * 30),
        "O3 P time, fresh order for each pass: wrong in at most 5% of samples in every world": bool(share("T") <= 0.05),
        "O4 P unit by unit: wrong in at most 5% of samples in every world": bool(share("U") <= 0.05),
        "O5 P control, one order for both passes: wrong in more than 5% of samples in some world": bool(share("C") > 0.05),
        "O6 P time: at least twice the pack headline's claims, fewer wrong than the pack unit rule": o6,
    }
    print("totals:", json.dumps(tot))
    print("the pack design:", json.dumps(beside))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, P=P, n=N, windows=G, delta=DELTA, reps=reps, B=B, seed=seed, ties="mean", rule="unit rule only",
                   totals=tot, the_pack_design_in_the_same_worlds=beside, expectations_written_before_the_run=expected, results=out),
              open(os.path.join(here, "one_unit_sim_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)

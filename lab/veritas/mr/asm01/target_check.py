#!/usr/bin/env python3
"""ASM-01 design check: which number are the claims about? The value with no loss, or the value with the loss built in.

SYNTHETIC. No benchmark, no program under test, no reader and no result of
any study is used. The earlier scripts and their outputs stay as they were.
analysis.py is a draft and is not frozen. Nothing here is adopted.

Why this exists. The other lab's review of section 35 (2026-12-13) pointed
out that the counts of claims set side by side there come from different
ways of making the data, and that each simulator worked out its own true
value afresh: in one world the one-unit schedule's true value is -0.0308
where the pack design's is +0.0667. A claim was counted right or wrong
against the value of its own world, with the loss built in. So "0 wrong"
for the one-unit schedule and "94 wrong" for the pack headline are not
verdicts about one number.

There is a number that does not depend on the schedule: the value the same
participants would have with no loss at all. It is what H1 is meant to be
about (do participants from different vendors convict different units), and
a reader that goes quiet for an hour is not a different vendor's blind spot.

Part A (read from committed outputs; nothing is sampled). For every world
of one_unit_sim_F4.json and its pack counterpart: the value with no loss of
its base, the value with the loss built in under each design, and the
claims of each design judged against the value with no loss. Also the one
comparison in which nothing differs but the rule: the six worlds with no
shock, where a window does nothing.

Part B (new samples). Section 35 tried silent loss for a stretch of time
only on bases whose value with no loss is under the margin, where loss
pushed the one-unit value further under and a refutation stayed right.
Here the same loss on the two bases over the margin (45% and 70%
family-specific), one unit to a call, fresh order for each pass, unit rule.

    target_check.py run [reps=1000] [B=1000] [seed=20261230] [jobs=4]
        Output: target_check_F4.json.

Expected, written before any run of this script (2026-12-13). Part A's
figures were seen in the committed outputs before this was written and are
not predictions; A1 to A3 only fix what is asserted. B1 to B4 are
predictions.
  A1  In the six worlds with no shock the two designs' values agree within
      0.002, and the unit rule alone makes between 1.3 and 1.7 times the
      claims of the pack headline.
  A2  In the nine worlds where every participant suffers silent loss for
      a stretch of time, the one-unit value lies BELOW the value with no
      loss and the pack design's value lies ABOVE it. In the three where
      only the strongest participant does, both lie above it and the pack
      design's lies further. (This lab first wrote "all twelve"; the check
      of part A against the committed outputs, before this script was
      hashed or part B run, showed the three, and the wording was put
      right.)
  A3  Judged against the value with no loss, the pack design's headline is
      wrong more often than against its own value in those twelve worlds.
  B1  P  On both bases the value falls as the loss grows.
  B2  P  On the 45% base (value with no loss about 0.075) the value with
         loss at 0.20 is under the margin of 0.05.
  B3  P  In that world the unit rule refutes in more than 5% of samples:
         right about the value with loss, wrong about the value with none.
  B4  P  Against the value with the loss built in, the unit rule is wrong
         in at most 5% of samples in each of the six worlds.
  What follows, fixed now. If B2 and B3 hold, silent loss can turn a true
  finding of complementarity into a refutation under the one-unit schedule,
  as it turned its absence into support under packs, and no ordering mends
  it: the claim has to name which number it is about, and the experiment
  has to measure silent loss and not assume it away. If they fail, the
  one-unit schedule holds the value near the one with no loss on these
  bases and that is reported.
"""
import json
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one_unit_sim as ou  # noqa: E402
import rule_sim2 as old  # noqa: E402

DELTA = ou.DELTA
OVER = ("45% family-specific", "70% family-specific")
RATES = (0.05, 0.10, 0.20)


def against(none, supported, refuted):
    """Claims wrong when judged against the value with no loss."""
    return supported if none < DELTA else refuted


def part_a(here):
    J = json.load(open(os.path.join(here, "one_unit_sim_F4.json")))
    PK = json.load(open(os.path.join(here, "veto_sim_persistent_F4.json")))
    PO = json.load(open(os.path.join(here, "veto_sim_F4.json")))
    none = {k.split(" | ")[0]: r["true_value"] for k, r in J["results"]["ordinary"].items() if k.endswith("| no shock")}
    quiet = [(k, r, PO["results"][k]) for k, r in J["results"]["ordinary"].items() if k.endswith("| no shock")]
    same = dict(worlds=len(quiet), largest_difference_of_value=max(abs(r["true_value"] - p["true_value"]) for _, r, p in quiet),
                unit_rule_one_unit=sum(r["claims"] for _, r, _ in quiet), unit_rule_packs=sum(p["claims_unit"] for _, _, p in quiet),
                headline_packs=sum(p["claims_headline"] for _, _, p in quiet),
                wrong=[sum(r["wrong"] for _, r, _ in quiet), sum(p["wrong_unit"] for _, _, p in quiet), sum(p["wrong_headline"] for _, _, p in quiet)])
    same["unit_rule_over_headline"] = round(same["unit_rule_one_unit"] / same["headline_packs"], 3)
    rows = {}
    packs = list(PK["results"].values())
    for mech in ("T", "U", "C"):
        rows[mech] = {}
        for (k, r), p in zip(J["results"][mech].items(), packs):
            b = none[k.split(" | ")[0]]
            rows[mech][k] = dict(value_with_no_loss=b, value_one_unit=r["true_value"], value_packs=p["true_value"],
                                 one_unit=dict(claims=r["claims"], wrong_against_own_value=r["wrong"],
                                               wrong_against_no_loss=against(b, r["supported"], r["refuted"])),
                                 pack_unit=dict(claims=p["claims_unit"], wrong_against_own_value=p["wrong_unit"],
                                                wrong_against_no_loss=against(b, p["supported_unit"], p["refuted_unit"])),
                                 pack_headline=dict(claims=p["claims_headline"], wrong_against_own_value=p["wrong_headline"],
                                                    wrong_against_no_loss=against(b, p["supported_headline"], p["refuted_headline"])))
    tot = {m: {d: {q: sum(r[d][q] for r in rows[m].values()) for q in ("claims", "wrong_against_own_value", "wrong_against_no_loss")}
               for d in ("one_unit", "pack_unit", "pack_headline")} for m in rows}
    return none, same, rows, tot


def run(a):
    reps = int(a[0]) if a else 1000
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20261230
    jobs = int(a[3]) if len(a) > 3 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    none, same, rows, tot = part_a(here)
    todo = [("none", b, dict(old.BASE[b]), "T", None, 0) for b in OVER]
    todo += [("T", f"{b} | every participant | {pi:.2f}", dict(old.BASE[b]), "T", dict(pi=pi, who="all"), reps) for b in OVER for pi in RATES]
    todo = [(w, g, k, sc, m, e, r, B, seed) for w, (g, k, sc, m, e, r) in enumerate(todo)]
    got = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, g, key, row in sorted(pool.imap_unordered(ou.world, todo)):
            got[(g, key)] = row
    b_none = {b: got[("none", b)]["true_value"] for b in OVER}
    b_rows = {}
    for (g, key), r in got.items():
        if g != "T":
            continue
        b = b_none[key.split(" | ")[0]]
        b_rows[key] = dict(value_with_no_loss=b, value_with_loss=r["true_value"], value_standard_error=r["true_value_standard_error"],
                           within_two_standard_errors_of_the_margin=r["true_value_within_two_standard_errors_of_the_margin"],
                           samples=r["samples"], claims=r["claims"], supported=r["supported"], refuted=r["refuted"],
                           wrong_against_own_value=r["wrong"], wrong_against_no_loss=against(b, r["supported"], r["refuted"]))
        print(f"B {key:55s} none {b:+.4f} with loss {r['true_value']:+.4f} | supported {r['supported']} refuted {r['refuted']}"
              f" | wrong: own {r['wrong']}, no loss {b_rows[key]['wrong_against_no_loss']}", flush=True)
    T = rows["T"]
    k45 = "45% family-specific | every participant | 0.20"
    falls = all(b_rows[f"{b} | every participant | 0.05"]["value_with_loss"] > b_rows[f"{b} | every participant | 0.10"]["value_with_loss"]
                > b_rows[f"{b} | every participant | 0.20"]["value_with_loss"] and b_none[b] > b_rows[f"{b} | every participant | 0.05"]["value_with_loss"]
                for b in OVER)
    expected = {
        "A1 no shock: values agree within 0.002, unit rule alone makes 1.3 to 1.7 times the pack headline's claims":
            bool(same["largest_difference_of_value"] <= 0.002 and 1.3 <= same["unit_rule_over_headline"] <= 1.7),
        "A2 silent loss for a stretch: every participant, one-unit value below the value with no loss and pack value above (nine); strongest only, both above and the pack value further (three)":
            bool(sum(r["value_one_unit"] < r["value_with_no_loss"] < r["value_packs"] for k, r in T.items() if "every participant" in k) == 9
                 and sum(r["value_with_no_loss"] < r["value_one_unit"] < r["value_packs"] for k, r in T.items() if "strongest" in k) == 3),
        "A3 against the value with no loss the pack headline is wrong more often than against its own value":
            bool(tot["T"]["pack_headline"]["wrong_against_no_loss"] > tot["T"]["pack_headline"]["wrong_against_own_value"]),
        "B1 P on both bases the value falls as the loss grows": bool(falls),
        "B2 P 45% base, loss 0.20: the value with loss is under the margin": bool(b_rows[k45]["value_with_loss"] < DELTA < b_none[OVER[0]]),
        "B3 P in that world the unit rule refutes in more than 5% of samples": bool(b_rows[k45]["refuted"] > 0.05 * reps),
        "B4 P against the value with loss: wrong in at most 5% of samples in each of the six": bool(max(r["wrong_against_own_value"] for r in b_rows.values()) <= 0.05 * reps),
    }
    print("same data, no shock:", json.dumps(same))
    print("totals, part A:", json.dumps(tot))
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=ou.F, n=ou.N, delta=DELTA, reps=reps, B=B, seed=seed, value_with_no_loss=dict(none, **{b + " (part B)": v for b, v in b_none.items()}),
                   part_A_no_shock_same_data=same, part_A_rows=rows, part_A_totals=tot, part_B=b_rows,
                   expectations_written_before_the_run=expected), open(os.path.join(here, "target_check_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2:])
    else:
        sys.exit(__doc__)

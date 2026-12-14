"""ASM-01 section 43: how much of "the verdict held at both ends" is resampling noise.

POST HOC. Written after the other lab's review of fcb80a3c, which pointed out that the endpoint check of section 39.4 compares three
verdicts (on the reads observed, and on the fillings at the two ends of the range), each computed with its own resampling draws. A
verdict near a threshold could then differ from another by the draws alone, and the count "held" would mix two things: what the
filling does to the interval, and Monte Carlo noise. Synthetic tables. No reader, no benchmark, no result of any study.

Three ways of computing the endpoint check on the same tables:
  separate   as in envelope.py: one stream of draws, used in turn for the three verdicts. Done twice, with two streams.
  common     the same resampled units for all three verdicts (the stream is restarted from one seed before each).
A single verdict on the reads observed is also computed twice with different streams, to count how often the draws alone change it.

Expectations, written before any run of this file (S follows from the definitions; P is a prediction):
  C1 S  with common draws, the verdict on the reads observed computed twice is the same in every sample.
  C2 P  a single verdict recomputed with fresh draws differs in at most 2% of the samples of every world.
  C3 P  in every world the count "held" with common draws differs from the count with separate draws by at most 3% of the samples.
  C4 P  two repetitions of the separate-draws check disagree on "held" in at most 5% of the samples of every world.
  C5 P  common draws never give fewer "held" than separate draws, in any world.
If C3 holds, most of "not held" in section 39.4 is the filling and not the draws. Whatever the outcome, common draws remove a source
of noise at no cost, and are put to the other lab as the form the endpoint check should take.

usage: python3 envelope_mc.py run [reps] [B] [seed] [jobs]
"""
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import envelope as env  # noqa: E402
import rule_sim2 as old  # noqa: E402


def verdict(Y, vendor, prog, rng, B):
    lead, everything = analysis.LEVELS[0], np.ones(Y.shape[2], bool)
    st = analysis.H1(Y, vendor, prog, "mean")
    if st.problems():
        return None
    L, U = analysis.unit_intervals(st, prog, rng, B, everything, (lead,))[lead]
    return int(analysis.verdict(L, U, env.DELTA))


def ends(X, vendor, prog):
    _, _, Xlo, Xhi = env.bound(X, vendor, prog)
    ex = env.exact2(X, vendor, prog)
    if ex is not None:
        _, _, Xlo, Xhi = ex
    return Xlo, Xhi


def held(v, vlo, vhi):
    return bool(v is not None and v == vlo == vhi)


def world(job):
    w, key, base, rate, reps, B, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(env.F))
    c = dict(samples=reps, undefined=0, claims_separate=0, claims_common=0, held_separate=0, held_separate_again=0, held_common=0,
             claims_held_separate=0, claims_held_common=0, single_verdict_differs=0, separate_checks_disagree=0,
             common_differs_from_separate=0, common_repeat_differs=0)
    for i in range(reps):
        X, prog, gone = env.sample(rng, dict(old.BASE[base]), "unit", rate)
        Xo = np.where(gone, np.nan, X)
        Xlo, Xhi = ends(Xo, vendor, prog)
        r1, r2 = np.random.default_rng([seed, w, i, 1]), np.random.default_rng([seed, w, i, 2])
        a = [verdict(Y, vendor, prog, r1, B) for Y in (Xo, Xlo, Xhi)]
        b = [verdict(Y, vendor, prog, r2, B) for Y in (Xo, Xlo, Xhi)]
        cm = [verdict(Y, vendor, prog, np.random.default_rng([seed, w, i, 3]), B) for Y in (Xo, Xlo, Xhi)]
        again = verdict(Xo, vendor, prog, np.random.default_rng([seed, w, i, 3]), B)
        if a[0] is None:
            c["undefined"] += 1
            continue
        ha, hb, hc = held(*a), held(*b), held(*cm)
        c["claims_separate"] += a[0] != 0
        c["claims_common"] += cm[0] != 0
        c["held_separate"] += ha
        c["held_separate_again"] += hb
        c["held_common"] += hc
        c["claims_held_separate"] += bool(a[0] != 0 and ha)
        c["claims_held_common"] += bool(cm[0] != 0 and hc)
        c["single_verdict_differs"] += a[0] != b[0]
        c["separate_checks_disagree"] += ha != hb
        c["common_differs_from_separate"] += ha != hc
        c["common_repeat_differs"] += again != cm[0]
    return w, key, dict(base=base, rate=rate, **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 200
    B = int(a[1]) if len(a) > 1 else 1000
    seed = int(a[2]) if len(a) > 2 else 20270108
    jobs = int(a[3]) if len(a) > 3 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    null, nested, mid = "null, re-run noise only", "pure rank, nested", "25% family-specific"
    todo = [(null, 0.005), (null, 0.02), (null, 0.05), (nested, 0.02), (mid, 0.02)]
    todo = [(w, f"{b} | unit | {r}", b, r, reps, B, seed) for w, (b, r) in enumerate(todo)]
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, key, row in sorted(pool.imap_unordered(world, todo)):
            out[key] = row
            print(f"{key:40s} undefined {row['undefined']:3d} | held: separate {row['held_separate']:4d}, again {row['held_separate_again']:4d},"
                  f" common {row['held_common']:4d} | single verdict differs {row['single_verdict_differs']:3d}"
                  f" | separate checks disagree {row['separate_checks_disagree']:3d} | common repeat differs {row['common_repeat_differs']}", flush=True)
    rows = list(out.values())
    expected = {
        "C1 S with common draws the verdict on the reads observed, computed twice, is the same in every sample":
            bool(all(r["common_repeat_differs"] == 0 for r in rows)),
        "C2 P a single verdict recomputed with fresh draws differs in at most 2% of the samples of every world":
            bool(all(r["single_verdict_differs"] <= 0.02 * reps for r in rows)),
        "C3 P the count held with common draws differs from the count with separate draws by at most 3% of the samples, in every world":
            bool(all(abs(r["held_common"] - r["held_separate"]) <= 0.03 * reps for r in rows)),
        "C4 P two repetitions of the separate-draws check disagree on held in at most 5% of the samples of every world":
            bool(all(r["separate_checks_disagree"] <= 0.05 * reps for r in rows)),
        "C5 P common draws never give fewer held than separate draws, in any world":
            bool(all(r["held_common"] >= r["held_separate"] for r in rows)),
    }
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=env.F, n=env.N, delta=env.DELTA, reps=reps, B=B, seed=seed, post_hoc=True,
                   expectations_written_before_this_run=expected, results=out),
              open(os.path.join(here, "envelope_mc_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(sys.argv[2:])
    else:
        print(__doc__)

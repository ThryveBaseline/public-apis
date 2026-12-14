"""ASM-01 section 43.3: does the verdict depend on the resampling draws, and how many draws make it not.

POST HOC. Written after envelope_mc.py (section 43.3) found that the module's verdict on one table, computed at 1,000 draws, changed
under fresh draws in up to 3 in 100 samples. The registered analysis uses 10,000 draws (section 9.2; analysis.decide, B=10000), so
that figure does not apply to it as it stands. This file measures the verdict of the unit interval at the lead level, as
analysis.decide computes it (analysis.unit_intervals, percentile ends, the statistic's undefined resamples at the worst end), on
complete synthetic tables with nothing missing. Synthetic. No reader, no benchmark, no result of any study.

For each sample, with draws in blocks of 10,000 (blocks from one stream are pooled):
  fixed B    the verdict from 2,500, 10,000 and 40,000 draws, each computed twice from two independent streams.
  reference  the verdict from 160,000 draws of a third stream: a stand-in for the verdict with unlimited draws.
  sequential a candidate rule. Start with one block of 10,000. On each side, the verdict turns on whether the share of draws at or
             beyond the margin (the undefined counted at the worst value) is below the level. If a two-sided 99.9% Clopper-Pearson
             interval for that share contains the level on either side, add a block and look again, up to 16 blocks. The verdict is
             then the module's, on all the draws taken. Computed twice from two independent streams.
The rule is in the family of sequential Monte Carlo tests whose decision differs from the unlimited-draws decision with a bounded
chance (Besag and Clifford, 1991; Fay and Follmann, 2002; Gandy, 2009; cited from memory, not re-read for this file).

Expectations, written before any run of this file (S follows from the definitions; P is a prediction):
  D1 S  the sequential rule never takes more than 16 blocks, and its verdict equals the module's percentile verdict on the draws it
        took (checked by recomputing in every sample).
  D2 P  at 10,000 draws a verdict recomputed from fresh draws differs in at most 1 in 100 samples, in every world.
  D3 P  pooled over the worlds, the samples whose verdict differs between two streams at 40,000 draws are at most 0.6 times those at
        10,000 (Monte Carlo error falls as one over the square root of the draws, which predicts about one half).
  D4 P  pooled over the worlds, the sequential rule's verdict differs between its two streams in at most 2 samples, and differs from
        the reference in at most 2.
  D5 P  the sequential rule takes on average at most 15,000 draws a verdict in every world.

usage: python3 mc_draws.py run [reps] [seed] [jobs]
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

N, F, DELTA = ou.N, ou.F, ou.DELTA
BLOCK, MAX_BLOCKS, CONF = 10_000, 16, 0.999
ALPHA = analysis.LEVELS[0]


def draws(st, prog, rng, blocks):
    everything = np.ones(prog.size, bool)
    return np.concatenate([st.boot(analysis.unit_weights(rng, prog, BLOCK, everything)) for _ in range(blocks)])


def module_verdict(st, est):
    """As analysis.unit_intervals computes it for the lead level, on the draws given."""
    d = st.scores()
    L, U = analysis.nearly_constant(d, *analysis.ends(est, ALPHA, st.lo, st.hi), ALPHA, st.lo, st.hi)
    return int(analysis.verdict(L, U, DELTA))


def tails(n, p):
    """P(Bin(n, p) <= k) and P(Bin(n, p) >= k) for every k, from the log of the probabilities, summed in a stable way."""
    k = np.arange(n + 1)
    lp = n * np.log1p(-p) + np.concatenate([[0.0], np.cumsum(np.log((n - k[:-1]) / (k[:-1] + 1)) + np.log(p / (1 - p)))])
    m = lp.max()
    q = np.exp(lp - m)
    return np.cumsum(q) / q.sum(), np.cumsum(q[::-1])[::-1] / q.sum()


_TAILS = {}


def cp_contains(k, n):
    """Whether the two-sided Clopper-Pearson interval at CONF for k of n contains ALPHA: by its definition, whether neither tail of
    Bin(n, ALPHA) at k is below (1 - CONF) / 2."""
    if n not in _TAILS:
        _TAILS[n] = tails(n, ALPHA)
    below, above = _TAILS[n]
    g = (1 - CONF) / 2
    return bool(below[k] >= g and above[k] >= g)


def settled(st, est):
    up = np.where(np.isnan(est), st.hi, est)
    down = np.where(np.isnan(est), st.lo, est)
    for k in (int((up >= DELTA).sum()), int((down <= DELTA).sum())):
        if cp_contains(k, est.size):
            return False
    return True


def sequential(st, prog, rng):
    est = draws(st, prog, rng, 1)
    while not settled(st, est) and est.size < MAX_BLOCKS * BLOCK:
        est = np.concatenate([est, draws(st, prog, rng, 1)])
    return module_verdict(st, est), est.size // BLOCK, est


def world(job):
    w, base, reps, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    c = dict(samples=reps, undefined=0, exact_interval=0, differs_2500=0, differs_10000=0, differs_40000=0,
             vs_reference_10000=0, sequential_differs=0, sequential_vs_reference=0, sequential_blocks=0, sequential_capped=0,
             sequential_identity_fails=0, claims_reference=0)
    for i in range(reps):
        X, prog, _ = old.gen(rng, N, F, ou.P, ou.K, dict(old.BASE[base]))
        st = analysis.H1(X, vendor, prog, "mean")
        if st.problems():
            c["undefined"] += 1
            continue
        if st.two_valued is not None:
            c["exact_interval"] += 1                         # the interval is exact there and draws play no part
            continue
        s = [np.random.default_rng([seed, w, i, j]) for j in range(5)]
        a, b = draws(st, prog, s[0], 4), draws(st, prog, s[1], 4)
        ref = module_verdict(st, draws(st, prog, s[2], 16))
        for n_, key in ((BLOCK // 4, "differs_2500"), (BLOCK, "differs_10000"), (4 * BLOCK, "differs_40000")):
            c[key] += module_verdict(st, a[:n_]) != module_verdict(st, b[:n_])
        c["vs_reference_10000"] += module_verdict(st, a[:BLOCK]) != ref
        (v1, k1, e1), (v2, k2, _) = sequential(st, prog, s[3]), sequential(st, prog, s[4])
        c["sequential_differs"] += v1 != v2
        c["sequential_vs_reference"] += v1 != ref
        c["sequential_blocks"] += k1 + k2
        c["sequential_capped"] += (k1 == MAX_BLOCKS) + (k2 == MAX_BLOCKS)
        c["sequential_identity_fails"] += int(k1 > MAX_BLOCKS or module_verdict(st, e1) != v1)
        c["claims_reference"] += ref != 0
    used = reps - c["undefined"] - c["exact_interval"]
    return w, base, dict(base=base, used=used, mean_draws_sequential=round(BLOCK * c["sequential_blocks"] / max(1, 2 * used), 1),
                         **{k: int(v) for k, v in c.items()})


def run(a):
    reps = int(a[0]) if a else 300
    seed = int(a[1]) if len(a) > 1 else 20270109
    jobs = int(a[2]) if len(a) > 2 else 4
    here = os.path.dirname(os.path.abspath(__file__))
    bases = ("null, re-run noise only", "25% family-specific", "45% family-specific")
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, base, row in sorted(pool.imap_unordered(world, [(w, b, reps, seed) for w, b in enumerate(bases)])):
            out[base] = row
            print(f"{base:26s} used {row['used']:4d} | differ between streams at 2.5k/10k/40k: {row['differs_2500']}/{row['differs_10000']}/"
                  f"{row['differs_40000']} | 10k vs reference {row['vs_reference_10000']} | sequential: differs {row['sequential_differs']},"
                  f" vs reference {row['sequential_vs_reference']}, mean draws {row['mean_draws_sequential']}, capped {row['sequential_capped']}", flush=True)
    rows = list(out.values())
    tot = lambda k: sum(r[k] for r in rows)
    expected = {
        "D1 S the sequential rule never takes more than 16 blocks and its verdict equals the module's on the draws it took":
            bool(tot("sequential_identity_fails") == 0),
        "D2 P at 10,000 draws a verdict recomputed from fresh draws differs in at most 1 in 100 samples, in every world":
            bool(all(r["differs_10000"] <= 0.01 * r["used"] for r in rows)),
        "D3 P pooled, samples that differ between streams at 40,000 draws are at most 0.6 times those at 10,000":
            bool(tot("differs_40000") <= 0.6 * tot("differs_10000")),
        "D4 P pooled, the sequential rule differs between its streams in at most 2 samples and from the reference in at most 2":
            bool(tot("sequential_differs") <= 2 and tot("sequential_vs_reference") <= 2),
        "D5 P the sequential rule takes on average at most 15,000 draws a verdict in every world":
            bool(all(r["mean_draws_sequential"] <= 15000 for r in rows)),
    }
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, n=N, delta=DELTA, alpha=ALPHA, block=BLOCK, max_blocks=MAX_BLOCKS, confidence=CONF, reps=reps, seed=seed,
                   post_hoc=True, expectations_written_before_this_run=expected, results=out),
              open(os.path.join(here, "mc_draws_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(sys.argv[2:])
    else:
        print(__doc__)

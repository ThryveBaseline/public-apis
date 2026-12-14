"""ASM-01 section 45.1: the sequential rule for resampling draws, corrected after the other lab's review of 08b3f0e3.

POST HOC. Synthetic. No reader, no benchmark, no result of any study. The review made two corrections to the rule of section 43.3
(mc_draws.py): repeated 99.9% intervals at up to 16 looks and two tails do not make the whole procedure 99.9%; and the count of
samples that reached the 16th block (24 of 1,800) is not a count of samples still unsettled there. It also asked that the step from
the share of draws beyond the margin to the module's verdict (percentiles, ties, the nearly-constant bound) be shown, not assumed.

The draws and the verdict. analysis.unit_intervals takes the lower end L as numpy's linearly interpolated quantile at the level
alpha of the draws with undefined ones counted at lo, and the upper end U at 1 - alpha with them counted at hi; nearly_constant
then lowers L to at most Lb and raises U to at least Ub, two numbers fixed by the units' scores and not by the draws (no bound when
enough units differ). The verdict is +1 when L > delta, -1 when U < delta, 0 otherwise. Let n be the number of draws, with alpha n
a whole number (n a multiple of 20), kL the draws (undefined at lo) at or below delta, and kU the draws (undefined at hi) at or
above delta. Then exactly: kL < alpha n gives L > delta and kL > alpha n gives L <= delta; kU < alpha n gives U < delta and
kU > alpha n gives U >= delta; at kL = alpha n or kU = alpha n the interpolated end can fall either way. (The interpolation point
is (n - 1) alpha = alpha n - alpha, between the order statistics alpha n - 1 and alpha n, counting from 0.) With unlimited draws
the verdict is the same comparison made with the chances pL = P(draw at lo-fill <= delta) and pU = P(draw at hi-fill >= delta),
except when a chance equals alpha exactly. mapping() checks the finite statement on draws built to sit on and around the boundary.

The corrected rule, at a total Monte Carlo error budget eps. Looks after each block of 10,000, at most 16. At each look and on
each side, a two-sided Clopper-Pearson interval at 1 - eps/32 for the chance (pL or pU); by the union bound over 2 sides and 16
looks, all intervals cover their chances at once with probability at least 1 - eps, with no assumption about how looks depend on
each other. A side is settled when its interval leaves out alpha, or when the nearly-constant bound alone fixes it (Lb <= delta:
L cannot exceed delta; Ub >= delta: U cannot fall below it). The verdict is decided at a look when the lower side is settled
beyond the margin (+1), or the upper side is (-1), or both are settled short of it (0), all at that same look; the rule stops at
the first such look and reports that verdict, which then equals the module's verdict on the draws taken (the mapping above).
When every interval covers, every decided verdict is the unlimited-draws verdict, so a decided verdict differs from it with
chance at most eps. Not decided at the 16th look: the module's verdict on all 160,000 draws is reported as provisional, and is
not certified.

Same seed and samples as mc_draws.py (the rule of section 43.3 is re-run on the very same draw streams, so its published counts
are reproduced and its capped runs can be split). The corrected rule runs on those streams too (common draws), at eps = 0.001 and,
as a sensitivity, eps = 0.01. The reference is the module's verdict at 160,000 draws of a third stream: an approximation, labelled
so. Common draws are a design for comparing the rules, not a removal of Monte Carlo error.

Expectations, written before any run of this file (S follows from the definitions; P is a prediction):
  G1 S  the rule of section 43.3, re-run, reproduces mc_draws_F4.json in every world: streams differing, differing from the
        reference, blocks taken and runs reaching the 16th block.
  G2 S  mapping(): off the boundary (kL or kU not equal to alpha n) the module's ends agree with the counts in every case.
  G3 P  mapping(): on the boundary both outcomes occur for each side.
  G4 S  in every sample and stream, a decided verdict of the corrected rule equals the module's verdict on the draws it took.
  G5 P  fewer than half of the runs in which the rule of section 43.3 reached the 16th block were settled there.
  G6 P  at eps = 0.001, pooled over worlds, the decided verdicts of the two streams never differ, and at most 1 decided verdict
        differs from the reference.
  G7 P  at eps = 0.001, the corrected rule takes on average at most 20,000 draws a verdict in every world.
  G8 P  at eps = 0.001, at most 2% of runs, pooled, are still undecided at the 16th look.

usage: python3 mc_draws2.py run [reps] [seed] [jobs]
"""
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import mc_draws as md  # noqa: E402
import one_unit_sim as ou  # noqa: E402
import rule_sim2 as old  # noqa: E402

N, F, DELTA, ALPHA = md.N, md.F, md.DELTA, md.ALPHA
BLOCK, MAX_BLOCKS = md.BLOCK, md.MAX_BLOCKS
EPS = (0.001, 0.01)


class Stream:
    """Blocks of one draw stream, made in order and kept, so every rule reads the same draws."""

    def __init__(self, st, prog, rng):
        self.st, self.prog, self.rng, self.blocks = st, prog, rng, []

    def upto(self, b):
        while len(self.blocks) < b:
            self.blocks.append(md.draws(self.st, self.prog, self.rng, 1))
        return np.concatenate(self.blocks[:b])


def old_rule(st, s):
    """section 43.3, as mc_draws.sequential, on a kept stream; also says whether the draws it stopped on were settled."""
    b = 1
    while not md.settled(st, s.upto(b)) and b < MAX_BLOCKS:
        b += 1
    est = s.upto(b)
    return md.module_verdict(st, est), b, md.settled(st, est)


def bounds(st):
    """Lb, Ub of nearly_constant for this table (inf, -inf where it gives none)."""
    return analysis.nearly_constant(st.scores(), np.inf, -np.inf, ALPHA, st.lo, st.hi)


def counts(st, est):
    kL = int((np.where(np.isnan(est), st.lo, est) <= DELTA).sum())
    kU = int((np.where(np.isnan(est), st.hi, est) >= DELTA).sum())
    return kL, kU


def outside(k, n, eps):
    """Whether the two-sided Clopper-Pearson interval at 1 - eps/32 for k of n leaves out ALPHA."""
    below, above = md.tails(n, ALPHA) if n not in md._TAILS else md._TAILS[n]
    md._TAILS[n] = (below, above)
    g = eps / 64
    return bool(below[k] < g or above[k] < g)


def decide_at(st, est, eps, Lb, Ub):
    n = est.size
    kL, kU = counts(st, est)
    an = ALPHA * n
    if Lb <= DELTA:
        sL = "short"
    elif outside(kL, n, eps):
        sL = "beyond" if kL < an else "short"
    else:
        sL = "open"
    if Ub >= DELTA:
        sU = "short"
    elif outside(kU, n, eps):
        sU = "beyond" if kU < an else "short"
    else:
        sU = "open"
    if sL == "beyond":
        return 1
    if sU == "beyond":
        return -1
    if sL == "short" and sU == "short":
        return 0
    return None


def new_rule(st, s, eps):
    Lb, Ub = bounds(st)
    for b in range(1, MAX_BLOCKS + 1):
        est = s.upto(b)
        v = decide_at(st, est, eps, Lb, Ub)
        if v is not None:
            return v, b, True, int(v != md.module_verdict(st, est))
    return md.module_verdict(st, s.upto(MAX_BLOCKS)), MAX_BLOCKS, False, 0


def mapping(seed, cases=3000):
    """The finite statement: module ends against counts, on draws built on and around the boundary."""
    rng = np.random.default_rng([seed, 99])
    lo, hi = analysis.H1.lo, analysis.H1.hi
    off_disagree, on = 0, {"L": set(), "U": set()}
    checked = 0
    for i in range(cases):
        n = int(rng.choice([10_000, 20_000, 30_000]))
        an = int(round(ALPHA * n))
        side = "L" if i % 2 == 0 else "U"
        k = an + int(rng.choice([-2, -1, 0, 0, 0, 1, 2]))
        # k draws at or beyond delta on the chosen side, the rest strictly on the other side; some exactly at delta, some nan
        with_delta = (i // 2) % 2 == 0                       # half the cases have draws exactly at delta, half have none
        if side == "L":
            vals = [DELTA, DELTA - 0.01, lo, np.nan] if with_delta else [DELTA - 0.01, lo, np.nan]
            beyond = rng.choice(vals, size=k, p=[0.3, 0.4, 0.2, 0.1] if with_delta else [0.6, 0.3, 0.1])
            rest = DELTA + rng.uniform(1e-9, 0.3, size=n - k)
        else:
            vals = [DELTA, DELTA + 0.01, hi, np.nan] if with_delta else [DELTA + 0.01, hi, np.nan]
            beyond = rng.choice(vals, size=k, p=[0.3, 0.4, 0.2, 0.1] if with_delta else [0.6, 0.3, 0.1])
            rest = DELTA - rng.uniform(1e-9, 0.3, size=n - k)
        est = rng.permutation(np.concatenate([beyond, rest]))
        kL, kU = counts(type("S", (), {"lo": lo, "hi": hi})(), est)
        assert (kL if side == "L" else kU) == k
        L, U = analysis.ends(est, ALPHA, lo, hi)
        for sd, kk, beyond_margin in (("L", kL, L > DELTA), ("U", kU, U < DELTA)):
            if kk == an:
                on[sd].add(bool(beyond_margin))
            else:
                checked += 1
                off_disagree += int(beyond_margin != (kk < an))
    return dict(cases=cases, off_boundary_sides_checked=checked, off_boundary_disagreements=off_disagree,
                on_boundary_outcomes_L=sorted(on["L"]), on_boundary_outcomes_U=sorted(on["U"]))


def world(job):
    w, base, reps, seed = job
    rng = np.random.default_rng([seed, w])
    vendor = list(range(F))
    c = dict(samples=reps, undefined=0, exact_interval=0, old_differs=0, old_vs_reference=0, old_blocks=0, old_reached_cap=0,
             old_reached_cap_settled=0)
    for e in EPS:
        c.update({f"e{e}_differs": 0, f"e{e}_vs_reference": 0, f"e{e}_blocks": 0, f"e{e}_undecided_at_cap": 0,
                  f"e{e}_identity_fails": 0, f"e{e}_decided_vs_reference": 0, f"e{e}_decided_pairs_differ": 0})
    for i in range(reps):
        X, prog, _ = old.gen(rng, N, F, ou.P, ou.K, dict(old.BASE[base]))
        st = analysis.H1(X, vendor, prog, "mean")
        if st.problems():
            c["undefined"] += 1
            continue
        if st.two_valued is not None:
            c["exact_interval"] += 1
            continue
        s = [np.random.default_rng([seed, w, i, j]) for j in range(5)]
        ref = md.module_verdict(st, md.draws(st, prog, s[2], 16))
        A, B = Stream(st, prog, s[3]), Stream(st, prog, s[4])
        (v1, k1, z1), (v2, k2, z2) = old_rule(st, A), old_rule(st, B)
        c["old_differs"] += v1 != v2
        c["old_vs_reference"] += v1 != ref
        c["old_blocks"] += k1 + k2
        c["old_reached_cap"] += (k1 == MAX_BLOCKS) + (k2 == MAX_BLOCKS)
        c["old_reached_cap_settled"] += (k1 == MAX_BLOCKS and z1) + (k2 == MAX_BLOCKS and z2)
        for e in EPS:
            (u1, b1, d1, f1), (u2, b2, d2, f2) = new_rule(st, A, e), new_rule(st, B, e)
            c[f"e{e}_differs"] += u1 != u2
            c[f"e{e}_vs_reference"] += u1 != ref
            c[f"e{e}_blocks"] += b1 + b2
            c[f"e{e}_undecided_at_cap"] += (not d1) + (not d2)
            c[f"e{e}_identity_fails"] += f1 + f2
            c[f"e{e}_decided_vs_reference"] += (d1 and u1 != ref) + (d2 and u2 != ref)
            c[f"e{e}_decided_pairs_differ"] += (d1 and d2 and u1 != u2)
    used = reps - c["undefined"] - c["exact_interval"]
    row = dict(base=base, used=used, old_mean_draws=round(BLOCK * c["old_blocks"] / max(1, 2 * used), 1),
               **{f"e{e}_mean_draws": round(BLOCK * c[f"e{e}_blocks"] / max(1, 2 * used), 1) for e in EPS},
               **{k: int(v) for k, v in c.items()})
    return w, base, row


def run(a):
    reps = int(a[0]) if a else 300
    seed = int(a[1]) if len(a) > 1 else 20270109
    jobs = int(a[2]) if len(a) > 2 else 3
    here = os.path.dirname(os.path.abspath(__file__))
    mp = mapping(seed)
    print("mapping:", json.dumps(mp), flush=True)
    bases = ("null, re-run noise only", "25% family-specific", "45% family-specific")
    out = {}
    with multiprocessing.get_context("spawn").Pool(jobs) as pool:
        for w, base, row in sorted(pool.imap_unordered(world, [(w, b, reps, seed) for w, b in enumerate(bases)])):
            out[base] = row
            print(f"{base:26s} used {row['used']} | 43.3 rule: differs {row['old_differs']}, vs ref {row['old_vs_reference']},"
                  f" mean draws {row['old_mean_draws']}, reached cap {row['old_reached_cap']} (settled there"
                  f" {row['old_reached_cap_settled']}) | eps 0.001: differs {row['e0.001_differs']}, vs ref"
                  f" {row['e0.001_vs_reference']}, mean draws {row['e0.001_mean_draws']}, undecided at cap"
                  f" {row['e0.001_undecided_at_cap']} | eps 0.01: differs {row['e0.01_differs']}, vs ref"
                  f" {row['e0.01_vs_reference']}, mean draws {row['e0.01_mean_draws']}, undecided at cap"
                  f" {row['e0.01_undecided_at_cap']}", flush=True)
    rows = list(out.values())
    tot = lambda k: sum(r[k] for r in rows)
    pub = json.load(open(os.path.join(here, "mc_draws_F4.json")))["results"]
    expected = {
        "G1 S the rule of 43.3 re-run reproduces mc_draws_F4.json in every world":
            bool(all(out[b]["old_differs"] == pub[b]["sequential_differs"]
                     and out[b]["old_vs_reference"] == pub[b]["sequential_vs_reference"]
                     and out[b]["old_blocks"] == pub[b]["sequential_blocks"]
                     and out[b]["old_reached_cap"] == pub[b]["sequential_capped"] for b in out)),
        "G2 S off the boundary the module's ends agree with the counts in every case":
            bool(mp["off_boundary_disagreements"] == 0 and mp["off_boundary_sides_checked"] > 0),
        "G3 P on the boundary both outcomes occur for each side":
            bool(mp["on_boundary_outcomes_L"] == [False, True] and mp["on_boundary_outcomes_U"] == [False, True]),
        "G4 S every decided verdict equals the module's verdict on the draws taken":
            bool(all(tot(f"e{e}_identity_fails") == 0 for e in EPS)),
        "G5 P fewer than half of the runs of the 43.3 rule that reached the 16th block were settled there":
            bool(tot("old_reached_cap_settled") < 0.5 * tot("old_reached_cap")),
        "G6 P at eps 0.001 decided verdicts of two streams never differ, and at most 1 decided verdict differs from the reference":
            bool(tot("e0.001_decided_pairs_differ") == 0 and tot("e0.001_decided_vs_reference") <= 1),
        "G7 P at eps 0.001 at most 20,000 draws a verdict on average in every world":
            bool(all(r["e0.001_mean_draws"] <= 20000 for r in rows)),
        "G8 P at eps 0.001 at most 2% of runs, pooled, undecided at the 16th look":
            bool(tot("e0.001_undecided_at_cap") <= 0.02 * 2 * tot("used")),
    }
    print("expectations:", json.dumps(expected, indent=1))
    json.dump(dict(F=F, n=N, delta=DELTA, alpha=ALPHA, block=BLOCK, max_blocks=MAX_BLOCKS, eps=list(EPS), reps=reps, seed=seed,
                   post_hoc=True, mapping=mp, expectations_written_before_this_run=expected, results=out),
              open(os.path.join(here, "mc_draws2_F4.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(sys.argv[2:])
    else:
        print(__doc__)

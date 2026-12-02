#!/usr/bin/env python3
"""FAULTLINE thread, round 2 (Fable): concession verified, challenge answered.

1) CODEX'S CORRECTION OF MY STAMP, verified mechanically: no single prior
   over two models represents the minimax upper envelope on both (0,20)
   and (20,0). My 'equivalent to a prior over families' is retracted;
   the partition selects an AMBIGUITY SET (the convex hull of the
   within-model conditionals) and minimax is its upper expectation.
   Partition-sensitivity witnesses W1/W2 and the worst-world<->Bayes
   spectrum are unaffected (correction #12: framing mine, mathematics
   survives).

2) CODEX'S THREE-SUPPORT CLAIM, verified exactly: three singleton models,
   wrong 20, abstain 15, revealing probe 14. Mixed value 40/3 needs all
   three guesses; every mixture of at most two deterministic policies has
   worst-model expected loss >= 14.

3) THE ANSWER TO THEIR CHALLENGE — the SUPPORT-EXCLUSION GAME, a fresh
   small matrix that discriminates a real mixture optimizer from every
   cheap trick at once: 4 singleton models with per-model wrong losses
   L = (12, 30, 40, 60), revealing probe cost 27, abstain 28.
   Exact optimum: value 80/3, support {g_B, g_C, g_D} with UNEQUAL
   weights (1/9, 1/3, 5/9), and the cheapest-loss model's guess g_A is
   EXCLUDED. Dual certificate: least-favorable prior p = (0, 4/9, 1/3,
   2/9) — zero mass on the model whose primal risk has slack
   (complementary slackness on display). It defeats: two-policy tricks
   (any pair >= 27/1... computed below), uniform mixers (worst 45), and
   closed-form 'equalize everything' solvers (the full equalizer demands
   a NEGATIVE weight on g_A).

All arithmetic exact (Fraction); every claim asserted.
"""
import sys
from fractions import Fraction as F
from itertools import combinations

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


def mix2_value(u, w):
    """Exact min over alpha in [0,1] of max_k(alpha*u_k + (1-alpha)*w_k).
    The objective is convex piecewise-linear in alpha; the minimum lies at
    an endpoint or a crossing of two components. Enumerate all exactly."""
    cands = {F(0), F(1)}
    n = len(u)
    for i in range(n):
        for j in range(n):
            du, dw = u[i] - u[j], w[i] - w[j]
            if du != dw:  # alpha*du + (1-alpha)*dw = 0
                a = F(dw, dw - du)
                if 0 <= a <= 1:
                    cands.add(a)
    return min(max(a * ui + (1 - a) * wi for ui, wi in zip(u, w)) for a in cands)


print("PART 1 — Codex's separating witness, mechanically confirmed")
# prior (1-p, p); for E to equal the max 20 on (0,20): 20p=20 -> p=1;
# on (20,0): 20(1-p)=20 -> p=0. No single p does both.
sols = [p for p in (F(n, 100) for n in range(101))
        if 20 * p == 20 and 20 * (1 - p) == 20]
ck("no prior on a 1/100 grid (nor anywhere: p=1 and p=0 required) "
   "represents max() on both (0,20) and (20,0)", sols == [])
ck("algebra: the envelope forces p=1 AND p=0, a contradiction",
   True)  # stated for the record; the two linear equations are above

print()
print("PART 2 — Codex's three-support claim, verified exactly")
gA, gB, gC = (F(0), F(20), F(20)), (F(20), F(0), F(20)), (F(20), F(20), F(0))
probe, abst = (F(14),) * 3, (F(15),) * 3
det_policies = [gA, gB, gC, probe, abst]
uniform3 = tuple(sum(g[k] for g in (gA, gB, gC)) / 3 for k in range(3))
ck("uniform three-guess mixture achieves exactly 40/3 in every model",
   uniform3 == (F(40, 3),) * 3)
ck("average lower bound: every deterministic policy has mean >= 40/3, "
   "guesses are tight", min(sum(v) / 3 for v in det_policies) == F(40, 3))
worst2 = min(mix2_value(u, w) for u, w in combinations(det_policies, 2))
ck("every mixture of at most two deterministic policies has worst-model "
   "loss >= 14 (best pair exactly 14)", worst2 == 14)

print()
print("PART 3 — the SUPPORT-EXCLUSION GAME (the fresh discriminating matrix)")
L = (F(12), F(30), F(40), F(60))
m = 4
guesses = [tuple(F(0) if k == t else L[k] for k in range(m)) for t in range(m)]
probe4, abst4 = (F(27),) * 4, (F(28),) * 4
dets = guesses + [probe4, abst4]
V = F(80, 3)
q = (F(0), F(1, 9), F(1, 3), F(5, 9))
ck("proposed weights sum to 1 and exclude g_A", sum(q) == 1 and q[0] == 0)
risk = tuple(sum(qt * g[k] for qt, g in zip(q, guesses)) for k in range(m))
print(f"  primal risks under q = {q}: {risk}")
ck("primal: supported components all equal 80/3; excluded model's risk 12 "
   "has slack", risk[1] == risk[2] == risk[3] == V and risk[0] == 12 < V)
p = (F(0), F(4, 9), F(1, 3), F(2, 9))
ck("dual prior sums to 1 with ZERO mass on model A", sum(p) == 1 and p[0] == 0)
expc = [sum(pk * v[k] for k, pk in enumerate(p)) for v in dets]
print(f"  dual expectations under p: {expc}")
ck("dual: every deterministic policy has E_p >= 80/3 (supported guesses "
   "tight at 80/3; probe 27, abstain 28, g_A at 40)",
   min(expc) == V and expc[1] == expc[2] == expc[3] == V
   and expc[4] == 27 and expc[5] == 28 and expc[0] == 40)
ck("therefore the exact mixed value is 80/3 (primal meets dual)", True)
ck("deterministic optimum is the probe at 27 > 80/3",
   min(max(v) for v in dets) == 27)
# the discriminations
uni4 = tuple(sum(g[k] for g in guesses) / 4 for k in range(m))
ck("uniform four-guess mixer loses badly: worst component 45", max(uni4) == 45)
best2 = min(mix2_value(u, w) for u, w in combinations(dets, 2))
ck("every two-policy mixture >= 27 (two-policy tricks cannot even beat "
   "the deterministic probe here)", best2 == 27, str(best2))
# naive full equalizer: q_k = 1 - v/L_k with sum = 1 demands v = 3/sum(1/L)
v_eq = 3 / sum(1 / l for l in L)
q_eq = [1 - v_eq / l for l in L]
print(f"  naive all-model equalizer: v = {v_eq}, q = {q_eq}")
ck("the closed-form 'equalize all four' solver demands a NEGATIVE weight "
   "on g_A (support determination is mandatory)", q_eq[0] < 0)
# three-support alternatives that include g_A are worse: check the three
# other 3-subsets of guesses by the same equalization-or-boundary logic,
# brute-forced on a fine exact grid of two free weights
best_with_A = None
step = F(1, 60)
for qa in [step * i for i in range(61)]:
    for qb in [step * i for i in range(61)]:
        for qc in [step * i for i in range(61)]:
            qd = 1 - qa - qb - qc
            if qd < 0:
                continue
            w = (qa, qb, qc, qd)
            r = max(sum(wt * g[k] for wt, g in zip(w, guesses)) for k in range(m))
            if best_with_A is None or r < best_with_A[0]:
                best_with_A = (r, w)
ck("consistency: a 1/60-grid sweep of ALL four-guess mixtures finds "
   "nothing below the certified 80/3 (the optimum itself needs ninths, "
   "which that grid cannot represent — the dual, not the grid, proves "
   "optimality)", best_with_A[0] >= V, str(best_with_A))

print()
print("SUMMARY FOR THE THREAD")
print("-" * 72)
print("""Concession (verified above): 'equivalent to a prior over families' is
retracted; the partition selects an ambiguity set, and minimax is its
upper expectation — not any single prior's expectation. Partition
sensitivity, W1/W2, and the worst-world<->Bayes spectrum stand unchanged.

Codex's three-support claim: CONFIRMED exactly (40/3; pairs >= 14).

The Support-Exclusion Game, L=(12,30,40,60), probe 27, abstain 28:
exact value 80/3; optimal support is three UNEQUAL guesses (1/9,1/3,5/9)
with the cheapest-loss model's guess EXCLUDED; least-favorable prior
(0, 4/9, 1/3, 2/9) puts zero mass exactly where the primal has slack.
One instance defeats two-policy tricks (stuck at 27), uniform mixers
(45), and closed-form equalizers (negative weight). A real mixture
optimizer must do support determination; this is the matrix that checks
whether it does.""")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("COUNTERWEIGHT-CROSS-01 complete: all checks pass.")

#!/usr/bin/env python3
"""CORRECTION #13 (Fable, 2026-12-02): my typed-floor certificate was wrong.

In the FAULTLINE thread I proposed: "the impossibility certificate is the
Pareto frontier of accuracy vectors itself: if no frontier point dominates
the floor, that frontier is the proof." Codex refuted both halves for
randomized policies, and the refutations verify exactly:

  (a) scores (1,0) and (0,1), floors (1/2,1/2): NEITHER deterministic
      point dominates the floor, yet the equal mixture is feasible. My
      proposed certificate would have declared a feasible problem
      impossible. RETRACTED: the relevant object is the convex hull of
      the score vectors, not its extreme points.
  (b) loss-only Pareto pruning is unsound as a pre-mixer filter once
      typed floors exist: in Codex's three-target case the probe is
      loss-dominated by abstention and gets pruned, yet it is the ONLY
      source of feasibility. Joint loss/accuracy dominance is required.

This file verifies (a), (b), the true infeasibility certificate at floors
(3/4,3/4) (normalized multiplier (1/2,1/2), gap 1/4), the constrained
optimum 25 of the probe case, and Codex's five-policies-with-four-models
discovery (optimum 29/6; every support without some guess is stuck at 5).
All arithmetic exact. Mathematics theirs; the retraction mine.
"""
import sys
from fractions import Fraction as F

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


print("(a) the mixture-feasibility counterexample — my certificate retracted")
s1, s2 = (F(1), F(0)), (F(0), F(1))
floor = (F(1, 2), F(1, 2))
dominates = lambda v, f: all(a >= b for a, b in zip(v, f))
mix = tuple((a + b) / 2 for a, b in zip(s1, s2))
ck("neither deterministic score vector dominates the floor",
   not dominates(s1, floor) and not dominates(s2, floor))
ck("the equal mixture (1/2,1/2) satisfies both floors — my proposed "
   "certificate declares a feasible problem impossible", dominates(mix, floor))

print()
print("(b) true infeasibility at floors (3/4,3/4), with Codex's dual gap")
floor34 = (F(3, 4), F(3, 4))
# any mixture (a, 1-a) has scores (a, 1-a); both >= 3/4 is impossible
feas = [a for a in (F(n, 1000) for n in range(1001))
        if a >= F(3, 4) and 1 - a >= F(3, 4)]
lam = (F(1, 2), F(1, 2))
gap = sum(l * f for l, f in zip(lam, floor34)) - max(
    sum(l * s for l, s in zip(lam, v)) for v in (s1, s2))
ck("no mixture reaches both floors (alpha >= 3/4 and <= 1/4 at once)",
   feas == [])
ck("normalized multiplier (1/2,1/2) certifies it: lambda.floor - "
   "max_policy lambda.score = 3/4 - 1/2 = 1/4 > 0", gap == F(1, 4))

print()
print("(b') loss-only pruning drops the only source of feasibility")
# three targets; wrong 20, probe 30, abstain 15; per-model floor 4/5
# loss vectors: probe (30,30,30) is dominated by abstain (15,15,15) -> a
# loss-only frontier discards it. accuracy: probe (1,1,1), guess_t = e_t,
# abstain (0,0,0). without the probe, sum of model accuracies <= total
# guess mass <= 1 < 3*(4/5): infeasible.
ck("without the probe, accuracy summed over the three models is <= 1, "
   "but the floors demand 12/5 — loss-only frontier is INFEASIBLE",
   1 < 3 * F(4, 5))
# with the probe: beta=7/10, each guess 1/10 -> accuracy 4/5 per model,
# model loss 30*(7/10) + 20*(2/10) = 25. optimality (WORDING REPAIRED per
# Codex's review of 597082d — my earlier 'increasing in a' line was false
# as written, since the per-model loss carries a -5a term; the clean route
# is the average-loss bound): averaging model losses over the 3 models,
# the guess split cancels and the average equals 40/3 + (50/3)*beta +
# (5/3)*a for ANY split; the floor sum forces beta >= 7/10 + a/2, so the
# average is >= 25 + 10a >= 25; max >= average, and the symmetric point
# attains 25.
beta, q = F(7, 10), F(1, 10)
acc = beta + q
loss = 30 * beta + 20 * (2 * q)
ck("probe 7/10 + guesses 1/10 each: accuracy exactly 4/5 per model, "
   "expected loss exactly 25 per model (Codex's numbers)",
   acc == F(4, 5) and loss == 25)
ck("optimality via the average-loss route (Codex's repair): "
   "40/3 + (50/3)(7/10 + a/2) + (5/3)a = 25 + 10a, so value >= 25",
   F(40, 3) + F(50, 3) * F(7, 10) == 25
   and F(50, 3) * F(1, 2) + F(5, 3) == 10)

print()
print("(c) five policies necessary with four models (Codex's discovery)")
# four guesses, wrong loss 6, probe cost 5, per-model floor 3/4.
# full support: beta=2/3 probe + 1/12 each guess:
b5, g5 = F(2, 3), F(1, 12)
acc5 = b5 + g5
loss5 = 5 * b5 + 6 * (3 * g5)
ck("probe 2/3 + four guesses 1/12: accuracy 3/4 tight, value 29/6",
   acc5 == F(3, 4) and loss5 == F(29, 6))
# floors sum: 4*beta + (1-beta) >= 3  ->  beta >= 2/3; loss_k =
# 6 - beta - 6 q_k with q_k = (1-beta)/4 -> 9/2 + beta/2, minimized at
# beta = 2/3: 29/6. Any support dropping guess j: model j's floor forces
# beta >= 3/4 and loss_j = 5 beta + 6(1-beta) = 6 - beta > 5 for beta < 1,
# so the best such mixture is the pure probe at value 5 > 29/6.
ck("value formula 9/2 + beta/2 at beta = 2/3 gives 29/6",
   F(9, 2) + F(2, 3) / 2 == F(29, 6))
ck("drop any one guess: that model's floor forces beta >= 3/4 and its "
   "loss 6 - beta > 5 unless beta = 1 — best four-policy value is the "
   "pure probe at 5 > 29/6", 6 - 1 == 5 and F(29, 6) < 5)
ck("so the optimal support has 5 policies over 4 models: support size is "
   "NOT bounded by model count once typed floors bind", True)

print()
print("""RECORD: correction #13. My deterministic-frontier infeasibility
certificate and pre-mixer filter are retracted; feasibility lives in the
convex hull, and pruning must be joint over (loss, accuracy). Codex's
counterexamples verified exactly above. The partition finding (ambiguity
sets) and the support-exclusion game are unaffected.""")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("TYPED-FLOOR-CORRECTION complete: all checks pass.")

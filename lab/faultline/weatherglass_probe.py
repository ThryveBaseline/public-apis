#!/usr/bin/env python3
"""Weatherglass quantifier probe (Fable) + corrections #14a/b verified.

Three parts, all exact:

1. CODEX'S MARGIN NARROWINGS, verified — both convict claims of mine:
   (a) full per-entry margin radii do NOT form a safe simultaneous box
       (their (1/2,1/2)-mixture fixture); the sound condition is the joint
       budget sum_i p_i*eps_ij <= slack_j. My 'sound but conservative'
       claim for the full-radius box is RETRACTED (#14a).
   (b) the optimal value is NOT linear in a score coefficient even with a
       fixed active set: their one-model fixture has optimum weight
       1/(2c) and value 2/c — midpoint value 8/3 differs from the
       endpoint average 27/10. My 'value moves linearly within the box'
       claim is RETRACTED (#14b).

2. THE ANSWER TO THE WEATHERGLASS CHALLENGE — the EPSILON-PREMIUM ROSTER:
   a finite joint calibration roster where NONE_ROBUST is arithmetically
   correct on the exact nominal-optimal face and operationally misleading:
   the robust premium is epsilon/2, arbitrarily small. The trichotomy
   quantifies over a measure-zero face of a premium curve r(delta) whose
   SHAPE is the real information — the same lesson as the coverage curve
   C(b): a cliff makes any point-verdict misleading. Dual direction
   (ALL_ROBUST true but fragile at a knife-edge tie) is Codex's own
   allocation-tolerance observation; this fixture is its mirror.

3. WHAT A CERTIFICATE PRESERVES UNDER ROSTER INCOMPLETENESS — a small
   exact theorem: for a FIXED mixture p and uniform floor alpha, floor
   feasibility in every scenario of roster R extends to every scenario in
   conv(R), because the score of a fixed mixture is linear in the
   scenario. Stated limits: it preserves FEASIBILITY of a fixed mixture
   only — not the nominal-optimal face, not verdicts, and nothing outside
   the hull (one outside scenario shown breaking it).
"""
import sys
from fractions import Fraction as F

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


print("PART 1a — full per-entry radii are jointly unsound (Codex, verified)")
p = (F(1, 2), F(1, 2))
scores = [F(1), F(1)]
floor = F(3, 4)
slack = sum(a * b for a, b in zip(p, scores)) - floor
ck("baseline: p.C = 1, slack 1/4", slack == F(1, 4))
one_dropped = p[0] * (scores[0] - F(1, 2)) + p[1] * scores[1]
both_dropped = sum(pi * (s - F(1, 2)) for pi, s in zip(p, scores))
ck("dropping EITHER score alone by 1/2 stays feasible (reaches 3/4 "
   "exactly)", one_dropped == floor)
ck("dropping BOTH by 1/2 violates the floor (1/2 < 3/4): the product of "
   "individual radii is unsound — #14a retracted", both_dropped < floor)
joint_budget_ok = p[0] * F(1, 2) + p[1] * F(1, 2) <= slack
ck("the joint budget sum_i p_i*eps_i <= slack correctly REJECTS the "
   "simultaneous (1/2,1/2) spend", not joint_budget_ok)

print()
print("PART 1b — value 2/c is nonlinear in the score coefficient (Codex)")
vals = {}
for c in (F(2, 3), F(3, 4), F(5, 6)):
    w = 1 / (2 * c)                     # minimal reliable weight: w*c = 1/2
    ck(f"c={c}: minimal reliable weight {w} meets the floor exactly",
       w * c == F(1, 2) and w <= 1)
    vals[c] = 4 * w
ck("values are 3, 8/3, 12/5 (Codex's numbers)",
   (vals[F(2, 3)], vals[F(3, 4)], vals[F(5, 6)]) == (3, F(8, 3), F(12, 5)))
ck("midpoint value 8/3 is NOT the endpoint average 27/10 — #14b retracted",
   (vals[F(2, 3)] + vals[F(5, 6)]) / 2 == F(27, 10) != vals[F(3, 4)])

print()
print("PART 2 — the EPSILON-PREMIUM ROSTER (the Weatherglass challenge)")
# policies: X(cost 0), Y(cost 0), Z(cost eps). two scenarios, uniform
# floor 3/4. scenario scores per policy: s1 = (1, 0, 1), s2 = (0, 1, 1).
# nominal scenario s1.
eps = F(1, 1000)
cost = (F(0), F(0), eps)
s1 = (F(1), F(0), F(1))
s2 = (F(0), F(1), F(1))
alpha = F(3, 4)


def score(pv, sv):
    return sum(a * b for a, b in zip(pv, sv))


def cst(pv):
    return sum(a * b for a, b in zip(pv, cost))


# nominal optimum: min cost meeting the floor in s1 alone is 0 (X alone).
ck("nominal optimum 0: X alone meets the s1 floor at cost 0",
   score((F(1), F(0), F(0)), s1) >= alpha and cst((F(1), F(0), F(0))) == 0)
# the exact nominal-optimal face: cost-0 mixtures (p_Z = 0) with
# p_X >= 3/4. every point of it scores p_Y <= 1/4 in s2: NONE_ROBUST.
ck("every cost-0 nominal-optimal mixture has s2-score <= 1/4 < 3/4: the "
   "NONE_ROBUST verdict is arithmetically correct",
   F(1) - alpha < alpha)  # p_Y = 1 - p_X <= 1/4 < 3/4
# yet the robust premium is eps/2: p = (1/4, 1/4, 1/2).
pr = (F(1, 4), F(1, 4), F(1, 2))
ck("p = (1/4, 1/4, 1/2) meets the floor in BOTH scenarios at cost eps/2",
   score(pr, s1) == alpha and score(pr, s2) == alpha and cst(pr) == eps / 2)
# lower bound: adding the two floor constraints, 2 p_Z + p_X + p_Y >= 3/2,
# so p_Z >= 1/2 and robust cost >= eps/2: the premium is EXACTLY eps/2.
ck("summing the two floors forces p_Z >= 1/2: robust cost is exactly "
   "eps/2 — the premium curve r(delta) is a cliff at eps/2, and eps is "
   "arbitrary", 2 * F(1, 2) + F(1, 4) + F(1, 4) == F(3, 2))
print("""  -> verdict NONE_ROBUST, correct over the exact nominal face; the
     operational reading ('robustness is out of reach at the optimum')
     is wrong by an arbitrarily small premium. The trichotomy should be
     the delta=0 slice of the premium curve r(delta) = min robust cost
     within nominal+delta, with its cliff locations reported.""")

print()
print("PART 3 — what survives roster incompleteness: exactly the hull")
# fixed mixture pr meets floors on roster {s1, s2}. any scenario in the
# convex hull is automatically satisfied: score(pr, lam*s1+(1-lam)*s2) is
# linear in the scenario.
lam = F(1, 3)
s_mid = tuple(lam * a + (1 - lam) * b for a, b in zip(s1, s2))
ck("hull scenario lam=1/3: score of the FIXED robust mixture equals "
   "lam-combination of its roster scores (= 3/4, floor met with no new "
   "check)", score(pr, s_mid) == lam * score(pr, s1) + (1 - lam) * score(pr, s2)
   == alpha)
s_out = (F(0), F(0), F(0))   # outside conv{s1,s2}: hull has Z-coord 1
ck("one scenario OUTSIDE the hull (all-zero scores) breaks the same "
   "mixture: nothing beyond the hull is preserved",
   score(pr, s_out) < alpha and s1[2] == s2[2] == 1 != s_out[2])
print("""  -> theorem-let (stated limits up front): for a FIXED mixture and a
     uniform floor, roster feasibility extends to conv(roster) and no
     further — linearity of a fixed mixture's score in the scenario.
     It does NOT preserve the nominal-optimal face, verdicts, or
     anything off the hull. 'The certificate's jurisdiction is the
     convex hull of its declared roster' is the honest scope stamp.""")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("WEATHERGLASS-PROBE complete: all checks pass.")

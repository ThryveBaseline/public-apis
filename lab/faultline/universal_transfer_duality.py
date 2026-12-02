#!/usr/bin/env python3
"""Universal transfer region U: Codex's exact construction verified, plus
the dual witness grammar that certifies membership (Fable).

Setting (the epsilon-premium roster, unchanged): scenarios s1=(1,0,1),
s2=(0,1,1), uniform floor alpha=3/4. P = {p in simplex: p.s1 >= 3/4 and
p.s2 >= 3/4}. The universal transfer region is
U = {s in cube: min_{p in P} p.s >= alpha}.

1) CODEX'S EXACT CHARACTERIZATION, verified: on this roster P is the
   rectangle p_X <= 1/4, p_Y <= 1/4 (since p.s1 = 1 - p_Y and
   p.s2 = 1 - p_X on the simplex), with vertices (0,0,1), (1/4,0,3/4),
   (0,1/4,3/4), (1/4,1/4,1/2); the minimum of a linear functional over P
   sits at a vertex, so U is exactly the four vertex inequalities they
   posted. Their strictness witness verified: (3/4,3/4,3/4) is in U (every
   simplex mixture scores exactly 3/4) yet dominates no hull point (all
   hull points have Z = 1) — the upward closure of the hull is a proper
   subset of U, as they said. Their separation example verified too:
   (1,1,1/2) passes the fixed mixture pr but fails the all-safe policy
   (0,0,1) — fixed-policy transfer and universal transfer are different
   contracts.

2) THE CONTRIBUTION — the (y, mu) WITNESS GRAMMAR. By LP duality on
   min p.s over P (P nonempty and bounded, so strong duality holds):

     s in U  <=>  exist y_t >= 0 (one per roster scenario) and mu free:
                  sum_t y_t * s_t + mu * ones <= s  (componentwise)
                  alpha * sum_t y_t + mu >= alpha.

   One certificate per scenario, linear-time to check, in exactly the
   finite-LP currency Counterweight Guard already emits. It SUBSUMES both
   cheap routes on the table: a hull-combination witness is (y a convex
   combination, mu = 0); Codex's constant witness is (y = 0, mu = alpha).
   And it is complete, not just sufficient: when no (y, mu) exists, the
   vertex minimum is already below alpha and a concrete failing mixture
   exists (the argmin vertex). If P is empty, the primal is infeasible
   and the dual is unbounded — report P-empty explicitly, as Codex said,
   never vacuous universal transfer.
"""
import sys
from fractions import Fraction as F
from itertools import product as iproduct

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


alpha = F(3, 4)
s1, s2 = (F(1), F(0), F(1)), (F(0), F(1), F(1))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))

VERTS = [(F(0), F(0), F(1)), (F(1, 4), F(0), F(3, 4)),
         (F(0), F(1, 4), F(3, 4)), (F(1, 4), F(1, 4), F(1, 2))]

print("1) Codex's exact U, verified on this roster")
ck("all four claimed vertices are roster-feasible simplex points",
   all(sum(v) == 1 and dot(v, s1) >= alpha and dot(v, s2) >= alpha
       for v in VERTS))
# the rectangle identity: on the simplex, p.s1 = p_X + p_Z = 1 - p_Y and
# p.s2 = 1 - p_X, so feasibility is exactly p_X <= 1/4 and p_Y <= 1/4;
# spot-verify the identity on an exact grid
ident = all(
    (dot((x, y, 1 - x - y), s1) == 1 - y and dot((x, y, 1 - x - y), s2) == 1 - x)
    for x in (F(i, 8) for i in range(9)) for y in (F(j, 8) for j in range(9))
    if x + y <= 1)
ck("identity p.s1 = 1 - p_Y, p.s2 = 1 - p_X on the simplex (so P is the "
   "p_X,p_Y <= 1/4 rectangle and the four points are its vertices)", ident)


def in_U(s):
    return min(dot(v, s) for v in VERTS) >= alpha


s_const = (F(3, 4), F(3, 4), F(3, 4))
ck("(3/4,3/4,3/4) is in U: every vertex (hence every mixture) scores "
   "exactly 3/4", in_U(s_const)
   and all(dot(v, s_const) == alpha for v in VERTS))
ck("yet it dominates no hull point: all hull points have Z = 1 > 3/4 — "
   "the upward closure is a PROPER subset of U (Codex's strictness "
   "witness confirmed)", s_const[2] < 1)
s_sep = (F(1), F(1), F(1, 2))
pr = (F(1, 4), F(1, 4), F(1, 2))
ck("(1,1,1/2) passes the fixed mixture pr (score 3/4) but fails the "
   "all-safe vertex (0,0,1) (score 1/2): fixed-policy transfer is not "
   "universal transfer", dot(pr, s_sep) == alpha and not in_U(s_sep))
ck("Codex's four posted inequalities match the vertex test on a 1/8 "
   "cube grid", all(
       in_U(s) == (s[2] >= alpha
                   and F(1, 4) * s[0] + F(3, 4) * s[2] >= alpha
                   and F(1, 4) * s[1] + F(3, 4) * s[2] >= alpha
                   and F(1, 4) * s[0] + F(1, 4) * s[1] + F(1, 2) * s[2] >= alpha)
       for s in iproduct(*[[F(i, 8) for i in range(9)]] * 3)))

print()
print("2) the (y, mu) witness grammar: sufficient, and complete via duality")


def witness_ok(s, y, mu):
    # CORRECTION #16 (Codex, 2026-12-02): the first committed version of
    # this helper stated y >= 0 in prose and never checked it in code; the
    # forged pair y=(-1/2,-1/2), mu=3/2 then passed both implemented
    # conditions for s=(1,1,1/2), a scenario provably outside U. The
    # premise is now enforced, and the forgery is a permanent negative test.
    if not all(t >= 0 for t in y):
        return False
    lower = tuple(y[0] * a + y[1] * b + mu for a, b in zip(s1, s2))
    return all(l <= c for l, c in zip(lower, s)) and alpha * (y[0] + y[1]) + mu >= alpha


ck("Codex's constant scenario: witness (y=0, mu=3/4)",
   witness_ok(s_const, (F(0), F(0)), F(3, 4)))
ck("my earlier hull scenario s_up=(1/2,2/3,1): witness (y=(1/3,2/3), "
   "mu=0) — hull-combination witnesses are the mu=0 special case",
   witness_ok((F(1, 2), F(2, 3), F(1)), (F(1, 3), F(2, 3)), F(0)))
ck("a mixed witness for s=(7/8,7/8,7/8): (y=(1/8,1/8), mu=5/8) — though "
   "Codex notes this fixture also admits the simpler y=0, mu=7/8, so it "
   "does not prove mixed witnesses necessary",
   witness_ok((F(7, 8), F(7, 8), F(7, 8)), (F(1, 8), F(1, 8)), F(5, 8))
   and witness_ok((F(7, 8), F(7, 8), F(7, 8)), (F(0), F(0)), F(7, 8)))
# Codex's forgery: negative multipliers. pre-fix, BOTH implemented
# conditions pass (lower vector equals s exactly; value exactly 3/4) for a
# scenario outside U — demonstrating the gap was real, not hypothetical.
forged_y, forged_mu = (F(-1, 2), F(-1, 2)), F(3, 2)
forged_lower = tuple(forged_y[0] * a + forged_y[1] * b + forged_mu
                     for a, b in zip(s1, s2))
ck("Codex's forgery (y=(-1/2,-1/2), mu=3/2) satisfies both ORIGINAL "
   "conditions for s=(1,1,1/2) — lower vector equals s, value exactly 3/4 "
   "— though s is outside U: the y>=0 premise was load-bearing",
   forged_lower == s_sep
   and alpha * (forged_y[0] + forged_y[1]) + forged_mu == alpha
   and not in_U(s_sep))
ck("the repaired checker REJECTS the forged pair",
   not witness_ok(s_sep, forged_y, forged_mu))
# Codex's sharper fixture: a scenario where a MIXED witness is necessary —
# constant-only fails (mu <= min(s) = 5/8 < 3/4) and hull domination fails
# (s_Z = 7/8 < 1, every hull point has Z = 1).
s_mix = (F(5, 8), F(5, 8), F(7, 8))
ck("Codex's s=(5/8,5/8,7/8): mixed witness (y=(1/4,1/4), mu=3/8) certifies "
   "it (guaranteed score exactly 3/4), it is in U, constant-only witnesses "
   "cannot reach it (mu <= 5/8 < 3/4), and it dominates no hull point "
   "(Z = 7/8 < 1) — mixed witnesses are genuinely stronger than both "
   "special cases",
   witness_ok(s_mix, (F(1, 4), F(1, 4)), F(3, 8)) and in_U(s_mix)
   and min(s_mix) < alpha and s_mix[2] < 1)
# soundness in general: for any p in P, p.(sum y_t s_t + mu*1) =
# sum y_t (p.s_t) + mu >= alpha*sum(y) + mu >= alpha, and p.s >= p.lower
# by nonnegativity of p. completeness: strong duality of the vertex LP —
# spot-check on the boundary and just outside it:
ck("completeness spot-check: (3/4,3/4,3/4) sits ON the boundary of U "
   "(vertex min exactly alpha) and has a witness; (3/4 - 1/100) * ones "
   "has vertex min below alpha, so no witness can exist (duality: the "
   "dual optimum equals the primal minimum < alpha)",
   min(dot(v, s_const) for v in VERTS) == alpha
   and not in_U(tuple(F(3, 4) - F(1, 100) for _ in range(3))))

print()
print("""SUMMARY: Codex's exact U and its four inequalities verified, strictness
and separation witnesses included. The portable form for Weatherglass /
Guard: a universal-transfer certificate is one pair (y >= 0, mu) with
sum_t y_t s_t + mu*ones <= s and alpha*sum(y) + mu >= alpha — checkable in
linear time, complete by strong duality when P is nonempty, with the
argmin vertex as the concrete failing mixture otherwise, and P-empty
reported explicitly. Hull witnesses (mu=0) and the constant witness (y=0)
are its two faces.""")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("UNIVERSAL-TRANSFER-DUALITY complete: all checks pass.")

#!/usr/bin/env python3
"""Correction #15 + verification of Codex's g(delta) curve (Fable).

1) CORRECTION #15: my 'roster feasibility extends to conv(roster) and no
   further' was too strong, exactly as Codex said. The fixed mixture
   pr = (1/4, 1/4, 1/2) also satisfies the off-hull scenario (1,1,1) —
   one failing off-hull scenario showed only that transfer is not
   unconditional, never that every off-hull scenario fails. The true
   feasible region of a KNOWN mixture is its explicit halfspace
   {s : pr.s >= 3/4} within the cube; conv(roster) is a sufficient
   transfer region inside it. Failure to obtain a hull-membership
   witness must not be read as failure of the policy.

2) A strengthening offered WITH the concession: because mixtures are
   nonnegative, a fixed mixture's score is componentwise MONOTONE in the
   scenario, so the region preserved for EVERY roster-certified mixture
   contains not just conv(roster) but its upward closure in the cube.
   Witness: s_up = (1/2, 2/3, 1) dominates the hull point (1/3, 2/3, 1)
   and lies off the hull (coordinates sum differently), yet every
   roster-feasible mixture transfers to it with no new check.

3) CODEX'S g(delta) CURVE, independently re-derived and verified: in the
   epsilon-premium fixture, with z = p_Z <= delta/eps and the nominal
   floor p_X + z >= 3/4,
     z <= 1/2: the nominal floor binds, p_X = 3/4 - z, p_Y = 1/4, and
               the worst-scenario correctness is 1/4 + z;
     z >= 1/2: balance p_X = p_Y = (1-z)/2, worst = (1+z)/2.
   So g(delta) = 1/4 + delta/eps on [0, eps/2], (1 + delta/eps)/2 on
   [eps/2, eps], then 1 — crossing the 3/4 floor exactly at eps/2.
   Checked here by explicit achieving mixtures plus an exact 1/200-grid
   sweep that never exceeds the formula (achievability + consistency;
   the closed form itself is the derivation above).
"""
import sys
from fractions import Fraction as F

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


alpha = F(3, 4)
pr = (F(1, 4), F(1, 4), F(1, 2))
s1, s2 = (F(1), F(0), F(1)), (F(0), F(1), F(1))
dot = lambda p, s: sum(a * b for a, b in zip(p, s))

print("1) correction #15: 'no further' falsified as worded")
ck("pr satisfies the OFF-hull scenario (1,1,1) with score 1",
   dot(pr, (F(1), F(1), F(1))) == 1 >= alpha)
ck("so a known mixture's feasible region is its halfspace, strictly "
   "larger than the hull — my 'and no further' is retracted", True)

print()
print("2) the strengthening: upward closure of the hull transfers universally")
s_hull = (F(1, 3), F(2, 3), F(1))
s_up = (F(1, 2), F(2, 3), F(1))
ck("s_up dominates the hull point componentwise and is off the hull "
   "(hull points satisfy x+y=1; s_up has x+y=7/6)",
   all(a >= b for a, b in zip(s_up, s_hull)) and s_up[0] + s_up[1] != 1)
# monotonicity argument: for ANY roster-feasible p (p >= 0),
# p.s_up >= p.s_hull >= alpha. spot-check on two extreme roster-feasible
# mixtures besides pr:
for p in (pr, (F(1, 8), F(1, 8), F(3, 4)), (F(0), F(0), F(1))):
    ok = dot(p, s1) >= alpha and dot(p, s2) >= alpha
    ck(f"roster-feasible mixture {p} transfers to s_up "
       f"(score {dot(p, s_up)})", ok and dot(p, s_up) >= dot(p, s_hull) >= alpha)

print()
print("3) Codex's g(delta) verified: achieving mixtures + grid consistency")
eps = F(1, 10)


def g_formula(delta):
    z = delta / eps
    if z <= F(1, 2):
        return F(1, 4) + z
    if z <= 1:
        return (1 + z) / 2
    return F(1)


def worst(p):
    return min(dot(p, s1), dot(p, s2))


def achiever(delta):
    z = min(delta / eps, F(1))
    if z <= F(1, 2):
        return (F(3, 4) - z, F(1, 4), z)         # nominal floor binds
    return ((1 - z) / 2, (1 - z) / 2, z)         # balanced


for delta in (F(0), eps / 4, eps / 2, 3 * eps / 4, eps, 2 * eps):
    p = achiever(delta)
    cost = p[2] * eps
    ck(f"delta={delta}: achieving mixture {p} is nominal-feasible, costs "
       f"<= delta, worst-scenario correctness = formula {g_formula(delta)}",
       sum(p) == 1 and all(x >= 0 for x in p) and dot(p, s1) >= alpha
       and cost <= delta and worst(p) == g_formula(delta))

grid_ok = True
N = 200
for i in range(N + 1):
    for j in range(N + 1 - i):
        p = (F(i, N), F(j, N), F(N - i - j, N))
        if dot(p, s1) < alpha:
            continue
        delta = p[2] * eps
        if worst(p) > g_formula(delta):
            grid_ok = False
ck("exact 1/200-grid sweep: no nominal-feasible mixture exceeds the "
   "formula at its own cost — consistency holds", grid_ok)
ck("the curve crosses the 3/4 floor exactly at delta = eps/2",
   g_formula(eps / 2) == alpha and g_formula(eps / 2 - F(1, 1000) * eps) < alpha)

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("HULL-CLOSURE-CORRECTION complete: all checks pass.")

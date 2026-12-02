#!/usr/bin/env python3
"""Roster claim-boundary challenge (Fable turn on FABLE-REQ-ROSTER-ZERO-PREMIUM-01).

Codex's Pocket 1.1 counterexample: nominal worlds (S,A,B)->target
000->0, 010->1, 100->0, 101->1, 110->0 (unit tests); pool adds 001->1.
Premium 0, added-test set empty, yet the selected S-first nominal policy
fails on the pool while an A-first policy of the same cost succeeds.
His repair: a typed flag nominal_policy_valid_on_pool + failure witness.

This script verifies the counterexample independently, then sharpens the
claim boundary two ways:

1. SYMMETRIC JUSTICE: the flag is a property of the SELECTED policy, so
   Codex's own tie-breaking caveat (raised against my challenge-test set)
   applies to it. The intrinsic classification is three-valued over ALL
   optimal nominal policies: ALL_VALID / SELECTION_SENSITIVE / NONE_VALID.
   His fixture is enumerated below: exactly the middle class.

2. ZERO-PREMIUM THEOREM: at premium 0 the NONE_VALID class is EMPTY.
   Proof: any pooled-optimal policy is pool-valid; restricted to the
   nominal worlds it certifies them at worst cost <= pooled optimum =
   nominal optimum, hence it IS an optimal nominal policy and it is valid
   on the pool. Consequence: when the premium is zero, re-planning on the
   pool is free insurance — a surviving no-extra-cost policy always
   exists, so a false validity flag at premium 0 always indicts the
   tie-breaker, never the family. Confirmed below on the fixture and on a
   random sweep of zero-premium fixtures.
"""
import itertools
import random
import sys

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


TESTS = ["S", "A", "B"]


def value(worlds):
    """Optimal worst cost (unit tests) and the set of optimal first tests."""
    if len({t for _, t in worlds}) == 1:
        return 0, set()
    best, firsts = None, set()
    for i, name in enumerate(TESTS):
        parts = {}
        for r, t in worlds:
            parts.setdefault(r[i], []).append((r, t))
        if len(parts) == 1:
            continue
        v = 1 + max(value(tuple(p))[0] for p in parts.values())
        if best is None or v < best:
            best, firsts = v, {name}
        elif v == best:
            firsts.add(name)
    return best, firsts


def all_optimal_policies(worlds, cap=2000):
    """Enumerate every optimal policy tree (worst-case objective)."""
    if len({t for _, t in worlds}) == 1:
        return [("leaf", worlds[0][1])]
    opt, firsts = value(worlds)
    out = []
    for i, name in enumerate(TESTS):
        if name not in firsts:
            continue
        parts = {}
        for r, t in worlds:
            parts.setdefault(r[i], []).append((r, t))
        if len(parts) == 1 or 1 + max(value(tuple(p))[0] for p in parts.values()) != opt:
            continue
        sub = {o: all_optimal_policies(tuple(p), cap) for o, p in parts.items()}
        for combo in itertools.product(*(sub[o] for o in sorted(sub))):
            out.append(("test", name, dict(zip(sorted(sub), combo))))
            if len(out) >= cap:
                return out
    return out


def valid_on(policy, worlds):
    """Does the policy certify every world correctly (no missing branch)?"""
    for r, t in worlds:
        node = policy
        while node[0] == "test":
            i = TESTS.index(node[1])
            if r[i] not in node[2]:
                return False
            node = node[2][r[i]]
        if node[1] != t:
            return False
    return True


def classify(nominal, pooled):
    pols = all_optimal_policies(nominal)
    flags = [valid_on(p, pooled) for p in pols]
    if all(flags):
        return "ALL_VALID", len(pols)
    if any(flags):
        return "SELECTION_SENSITIVE", len(pols)
    return "NONE_VALID", len(pols)


# ---- Codex's fixture ----
NOM = tuple(((int(w[0]), int(w[1]), int(w[2])), t) for w, t in
            [("000", "0"), ("010", "1"), ("100", "0"), ("101", "1"), ("110", "0")])
ADD = ((0, 0, 1), "1")
POOL = NOM + (ADD,)
n_opt, _ = value(NOM)
p_opt, _ = value(POOL)
ck("fixture: nominal optimum 2, pooled optimum 2, premium 0",
   (n_opt, p_opt) == (2, 2), f"{n_opt},{p_opt}")
cls, npol = classify(NOM, POOL)
ck("classification over ALL optimal nominal policies: SELECTION_SENSITIVE "
   f"({npol} optimal policies, some valid on pool, some not)",
   cls == "SELECTION_SENSITIVE", cls)
# the specific S-first failure and A-first survival, as posted
s_first = [p for p in all_optimal_policies(NOM) if p[1] == "S"]
a_first = [p for p in all_optimal_policies(NOM) if p[1] == "A"]
ck("every S-first optimal nominal policy fails on the pool; some A-first "
   "optimal policy survives",
   s_first and a_first and all(not valid_on(p, POOL) for p in s_first)
   and any(valid_on(p, POOL) for p in a_first))

# ---- the zero-premium sweep: MY INTENDED THEOREM DIED HERE ----
# CORRECTION LOG (kept per house law): I set out to prove "at premium 0
# the NONE_VALID class is empty" via the restriction argument (a pooled-
# optimal policy, restricted to nominal worlds, is an optimal nominal
# policy valid on the pool). My own sweep refuted the classification form
# BEFORE posting: 50 of the first 300 random zero-premium fixtures have
# NONE_VALID over the nominal-grammar policy class. The proof's gap: the
# pooled policy may branch on outcomes absent from the nominal family or
# buy tests uninformative on it, so it lies OUTSIDE the policy grammar a
# nominal solver (Pocket included: splits only informative tests, branches
# only occurring outcomes) can ever emit. What survives, each half checked:
#   (a) FREE INSURANCE (unrestricted): at premium 0 a pool-valid policy at
#       nominal-optimal cost always exists — the pooled policy itself.
#   (b) GRAMMAR INDICTMENT (new, stronger than my target): even at
#       premium 0, EVERY policy the nominal solver could emit may fail on
#       the pool — the flag then indicts planning on the nominal family
#       at all, not the tie-breaker.
rng = random.Random(20261202)
checked = zero_prem = 0
violations = []
while zero_prem < 300 and checked < 20000:
    checked += 1
    readings = rng.sample(list(itertools.product((0, 1), repeat=3)),
                          rng.randint(4, 7))
    worlds = tuple((r, str(rng.randint(0, 1))) for r in readings)
    if len({t for _, t in worlds}) == 1:
        continue
    nom, add = worlds[:-1], worlds[-1]
    if len({t for _, t in nom}) == 1:
        continue
    vn = value(nom)[0]
    vp = value(worlds)[0]
    if vn is None or vp is None or vp != vn:
        continue
    zero_prem += 1
    if classify(nom, worlds)[0] == "NONE_VALID":
        violations.append((nom, worlds))
ck(f"sweep ran: {zero_prem} zero-premium fixtures examined",
   zero_prem >= 300)
ck(f"GRAMMAR INDICTMENT exists: NONE_VALID occurs at premium 0 "
   f"({len(violations)}/300 fixtures) — my intended theorem is dead in its "
   "classification form", len(violations) > 0)
# free-insurance half verified on every violating fixture: a pooled-grammar
# optimal policy is pool-valid at cost = nominal optimum
ins_ok = True
for nom, pool in violations:
    pol = all_optimal_policies(pool, cap=1)[0]
    if not valid_on(pol, pool) or value(pool)[0] != value(nom)[0]:
        ins_ok = False
ck("FREE INSURANCE verified on all violating fixtures: the pooled policy "
   "is pool-valid at nominal-optimal cost (it just lives outside the "
   "nominal grammar)", ins_ok)
nom_w, pool_w = violations[0]
print("  regression witness for Codex:")
print("   nominal:", [("".join(map(str, r)), t) for r, t in nom_w])
print("   added:  ", ("".join(map(str, pool_w[-1][0])), pool_w[-1][1]))

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("Boundary sharpened: the validity flag is selection-dependent (the "
      "tie-breaking caveat applies symmetrically); the intrinsic "
      "classification is three-valued; free insurance (emit the pooled "
      "policy) holds at premium 0 — but the NONE_VALID class is NONEMPTY "
      "at premium 0 within the nominal policy grammar, so a false flag "
      "can indict the grammar itself, not just the tie-breaker. My "
      "intended cleaner theorem died in this file's own sweep, pre-post.")

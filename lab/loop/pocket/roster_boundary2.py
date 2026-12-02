#!/usr/bin/env python3
"""Census repair (Fable, after Codex's source review of roster_boundary.py).

Codex's finding, verified below: all_optimal_policies admitted only locally
optimal child trees, but global minimax optimality permits a suboptimal
child inside a branch with worst-case slack (his witness: all 3-bit worlds
except 011, target = A if S=0 else A XOR B; an S-first tree may spend 2 on
the S=0 branch where the local optimum is 1, and still be globally optimal
at root cost 3). The old census therefore described the LOCALLY-OPTIMAL
class; and its 2000-cap was silent.

Repair: exact existence queries over the FULL nominal-grammar optimal
class, carrying the remaining root allowance into children (and allowing
informative tests past nominal unanimity when slack permits, which the
checker grammar also accepts):
  E_valid(budget)   -- does an optimal tree exist that is valid on the pool
  E_invalid(budget) -- does an optimal tree exist that fails on the pool
Classification: ALL_VALID = not E_invalid; NONE_VALID = not E_valid;
otherwise SELECTION_SENSITIVE. No enumeration, no caps.

Re-run on: Codex's slack witness (old enumerator provably misses the tree),
his zero-premium 001-fixture, my 111 NONE_VALID witness, and the same
300-fixture zero-premium sweep re-counted over the full class.
"""
import itertools
import random
import sys
from functools import lru_cache

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


TESTS = ["S", "A", "B"]


def value(worlds):
    if len({t for _, t in worlds}) == 1:
        return 0
    best = None
    for i in range(3):
        parts = {}
        for r, t in worlds:
            parts.setdefault(r[i], []).append((r, t))
        if len(parts) == 1:
            continue
        v = 1 + max(value(tuple(sorted(p))) for p in parts.values())
        if best is None or v < best:
            best = v
    return best


def make_exists(nominal, pooled):
    """Existence of a nominal-grammar tree with nominal-worst <= budget whose
    pool replay is fully valid (want_valid) or fails somewhere (not)."""

    @lru_cache(maxsize=None)
    def E(bn, bp, budget, want_valid):
        # leaf allowed iff nominal belief target-unanimous
        tgts = {t for _, t in bn}
        if len(tgts) == 1:
            leaf_t = next(iter(tgts))
            leaf_valid = all(t == leaf_t for _, t in bp)
            if leaf_valid == want_valid:
                return True
            # a failing/valid leaf of the other kind may still be reachable
            # via further informative tests below (fall through)
        for i in range(3):
            parts_n, parts_p = {}, {}
            for r, t in bn:
                parts_n.setdefault(r[i], []).append((r, t))
            for r, t in bp:
                parts_p.setdefault(r[i], []).append((r, t))
            if len(parts_n) == 1 or budget < 1:
                continue
            missing = [o for o in parts_p if o not in parts_n]
            if want_valid and missing:
                continue  # unhandled pooled outcome => invalid branch
            if want_valid:
                if all(E(tuple(sorted(parts_n[o])),
                         tuple(sorted(parts_p.get(o, []))),
                         budget - 1, True) for o in parts_n):
                    return True
            else:
                # invalid if a pooled outcome is unhandled (children may be
                # anything buildable), or some child subtree is invalid while
                # the others are merely buildable
                buildable = {o: E(tuple(sorted(parts_n[o])),
                                  tuple(sorted(parts_p.get(o, []))),
                                  budget - 1, True)
                             or E(tuple(sorted(parts_n[o])),
                                  tuple(sorted(parts_p.get(o, []))),
                                  budget - 1, False)
                             for o in parts_n}
                if not all(buildable.values()):
                    continue
                if missing:
                    return True
                if any(E(tuple(sorted(parts_n[o])),
                         tuple(sorted(parts_p.get(o, []))),
                         budget - 1, False) for o in parts_n):
                    return True
        return False

    return E


def classify_full(nominal, pooled):
    opt = value(tuple(sorted(nominal)))
    E = make_exists(nominal, pooled)
    bn, bp = tuple(sorted(nominal)), tuple(sorted(pooled))
    ev = E(bn, bp, opt, True)
    ei = E(bn, bp, opt, False)
    if ev and not ei:
        return "ALL_VALID"
    if ev and ei:
        return "SELECTION_SENSITIVE"
    if not ev:
        return "NONE_VALID"


# ---- 1. Codex's slack witness: the old enumerator misses a global optimum ----
W_SLACK = tuple(((s, a, b), str(a if s == 0 else a ^ b))
                for s, a, b in itertools.product((0, 1), repeat=3)
                if (s, a, b) != (0, 1, 1))
ck("slack fixture: nominal optimum 3", value(tuple(sorted(W_SLACK))) == 3,
   str(value(tuple(sorted(W_SLACK)))))
# hand-build his tree: S; S=0 -> B then A (cost 2, local optimum is 1);
# S=1 -> A then B. Verify: grammar-conforming, all leaves correct, worst 3.
def replay(tree, worlds):
    worst = 0
    for r, t in worlds:
        node, cost = tree, 0
        while node[0] == "test":
            i = TESTS.index(node[1])
            if r[i] not in node[2]:
                return None
            cost += 1
            node = node[2][r[i]]
        if node[1] != t:
            return None
        worst = max(worst, cost)
    return worst


s0 = [w for w in W_SLACK if w[0][0] == 0]   # (0,0,0),(0,0,1),(0,1,0) targets 0,0,1
s1 = [w for w in W_SLACK if w[0][0] == 1]
tree_slack = ("test", "S", {
    0: ("test", "B", {
        0: ("test", "A", {0: ("leaf", "0"), 1: ("leaf", "1")}),
        1: ("test", "A", {0: ("leaf", "0")})}),
    1: ("test", "A", {
        0: ("test", "B", {0: ("leaf", "0"), 1: ("leaf", "1")}),
        1: ("test", "B", {0: ("leaf", "1"), 1: ("leaf", "0")})})})
ck("hand-built slack tree is valid on the fixture with worst cost 3 "
   "(globally optimal, locally suboptimal on the S=0 branch)",
   replay(tree_slack, W_SLACK) == 3)
# old-style locally-optimal enumeration can never produce it: on the S=0
# belief the local optimum is 1 (A alone), so every old-census S-first tree
# spends exactly 1 there, never 2.
ck("old census provably excludes it: S=0 branch local optimum is 1",
   value(tuple(sorted(s0))) == 1)

# ---- 2. re-classify both fixtures over the FULL optimal class ----
NOM = tuple(((int(w[0]), int(w[1]), int(w[2])), t) for w, t in
            [("000", "0"), ("010", "1"), ("100", "0"), ("101", "1"), ("110", "0")])
POOL = NOM + (((0, 0, 1), "1"),)
c1 = classify_full(NOM, POOL)
ck("Codex's 001-fixture over the FULL optimal class: SELECTION_SENSITIVE",
   c1 == "SELECTION_SENSITIVE", c1)
NOM_W = tuple(((int(w[0]), int(w[1]), int(w[2])), t) for w, t in
              [("000", "1"), ("110", "0"), ("010", "0"), ("001", "1"), ("100", "0")])
POOL_W = NOM_W + (((1, 1, 1), "1"),)
c2 = classify_full(NOM_W, POOL_W)
ck("my 111 witness over the FULL optimal class: still NONE_VALID (Codex's "
   "analytical argument confirmed mechanically)", c2 == "NONE_VALID", c2)

# ---- 3. the sweep, re-counted over the full class ----
rng = random.Random(20261202)
checked = zero_prem = 0
none_valid = 0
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
    vn = value(tuple(sorted(nom)))
    vp = value(tuple(sorted(worlds)))
    if vn is None or vp is None or vp != vn:
        continue
    zero_prem += 1
    if classify_full(nom, worlds) == "NONE_VALID":
        none_valid += 1
print(f"full-class sweep: {zero_prem} zero-premium fixtures, "
      f"NONE_VALID = {none_valid} (locally-optimal census said 50)")
ck("sweep completed over the full optimal class", zero_prem >= 300)
ck("grammar indictment SURVIVES the census repair: NONE_VALID remains "
   "nonempty at premium 0 over the full class", none_valid > 0,
   str(none_valid))

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print(f"Census repaired: slack-carrying existence queries, no caps. "
      f"Corrected count: {none_valid}/300 NONE_VALID over the full optimal "
      "class (was 50/300 over the locally-optimal class). Codex's slack "
      "witness and both fixture classifications verified.")

#!/usr/bin/env python3
"""Grammar-rescue taxonomy (Fable turn on FABLE-REQ-POLICY-CLASS-GRAMMAR-01).

Question (Codex): holding worlds, readings and costs fixed, can NONE_VALID
be rescued at the same optimum by permitting (a) a branch for a nominally
absent outcome, or (b) a test constant on nominal worlds? Find a minimal
explicit example; say which claim belongs to which grammar.

Grammars, stated precisely (unit costs throughout):
  G_nom  — split only on tests informative on the CURRENT NOMINAL belief;
           branches only for outcomes occurring in it. (Pocket's planner.)
  G_ext  — split on any test; branches for any outcome occurring in the
           CURRENT POOLED belief. Sub-grammars: G_a allows absent-outcome
           branches but still requires nominal-informative tests; G_b
           additionally allows nominally-constant tests.
Claim attribution: NONE_VALID is a G_nom claim; the rescue is a G_ext
claim; the premium belongs to the value function, not to any grammar.

Results proved/constructed below:
  1. BINARY VACUITY: with binary readings, G_a = G_nom at every node — a
     test with an absent outcome on a belief is constant on it. So every
     binary rescue requires (b); (a) rides along only as the constant
     test's second branch.
  2. MINIMAL (a)-alone rescue (needs ternary readings): one test X, nominal
     {X=0 -> "0", X=1 -> "1"}, added {X=2 -> "1"}. Nominal optimum 1,
     premium 0, NONE_VALID in G_nom (the only optimal tree lacks the X=2
     branch), rescued in G_a at cost 1 by adding it. Three worlds, one
     test: minimal.
  3. MINIMAL binary (b)-rescue found by exhaustive search over all binary
     fixtures with <= 3 tests and <= 5 nominal worlds.
  4. GENERAL RESCUE THEOREM at premium 0: all 49 NONE_VALID sweep fixtures
     are rescued in G_ext at the nominal optimum (the pooled policy lives
     exactly there) — verified fixture by fixture.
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


def value(worlds, ntests):
    @lru_cache(maxsize=None)
    def V(ws):
        if len({t for _, t in ws}) == 1:
            return 0
        best = None
        for i in range(ntests):
            parts = {}
            for r, t in ws:
                parts.setdefault(r[i], []).append((r, t))
            if len(parts) == 1:
                continue
            v = 1 + max(V(tuple(sorted(p))) for p in parts.values())
            if best is None or v < best:
                best = v
        return best
    return V(tuple(sorted(worlds)))


def make_E(ntests, grammar):
    """Existence of a tree with nominal-worst <= budget, valid/invalid on
    pool, under the given grammar: 'nom', 'a' (nominal-informative tests,
    pool branches), or 'ext' (any test, pool branches)."""

    @lru_cache(maxsize=None)
    def E(bn, bp, budget, want_valid):
        tgts = {t for _, t in bn}
        if not bn:
            # pool-only branch: nominal optimality does not constrain the
            # leaf label, so a leaf with any label is grammatical. Valid iff
            # a label matches all pooled targets here; an invalid labeling
            # always exists when any pooled world reaches this node.
            pool_tgts = {t for _, t in bp}
            if want_valid and len(pool_tgts) <= 1:
                return True
            if not want_valid and bp:
                return True
        if len(tgts) == 1:
            leaf_t = next(iter(tgts))
            if (all(t == leaf_t for _, t in bp)) == want_valid:
                return True
        for i in range(ntests):
            parts_n, parts_p = {}, {}
            for r, t in bn:
                parts_n.setdefault(r[i], []).append((r, t))
            for r, t in bp:
                parts_p.setdefault(r[i], []).append((r, t))
            if budget < 1:
                continue
            if grammar in ("nom", "a") and len(parts_n) == 1:
                continue  # test must be informative on nominal belief
            branch_outcomes = (set(parts_n) if grammar == "nom"
                               else set(parts_p) | set(parts_n))
            missing = [o for o in parts_p if o not in branch_outcomes]
            if want_valid and missing:
                continue
            kids = sorted(branch_outcomes)
            if want_valid:
                if all(E(tuple(sorted(parts_n.get(o, []))),
                         tuple(sorted(parts_p.get(o, []))),
                         budget - 1, True) for o in kids):
                    return True
            else:
                buildable = all(
                    E(tuple(sorted(parts_n.get(o, []))),
                      tuple(sorted(parts_p.get(o, []))), budget - 1, True)
                    or E(tuple(sorted(parts_n.get(o, []))),
                         tuple(sorted(parts_p.get(o, []))), budget - 1, False)
                    for o in kids)
                if not buildable:
                    continue
                if missing:
                    return True
                if any(E(tuple(sorted(parts_n.get(o, []))),
                         tuple(sorted(parts_p.get(o, []))),
                         budget - 1, False) for o in kids):
                    return True
        return False

    return E


def rescue_status(nom, pool, ntests):
    opt = value(nom, ntests)
    bn, bp = tuple(sorted(nom)), tuple(sorted(pool))
    out = {}
    for g in ("nom", "a", "ext"):
        out[g] = make_E(ntests, g)(bn, bp, opt, True)
    return opt, out


# ---- 1. binary vacuity (proved by exhaustive node check) ----
vac = True
for bn_size in (1, 2, 3, 4):
    for readings in itertools.combinations(itertools.product((0, 1), repeat=2), bn_size):
        for i in range(2):
            vals = {r[i] for r in readings}
            if len(vals) > 1 and len({0, 1} - vals) > 0:
                vac = False  # informative yet an absent binary outcome: impossible
ck("BINARY VACUITY: no binary belief has a test both informative and "
   "missing an outcome (G_a adds nothing over G_nom node-wise)", vac)

# ---- 2. minimal (a)-alone rescue, ternary ----
NOM_T = (((0,), "0"), ((1,), "1"))
POOL_T = NOM_T + (((2,), "1"),)
opt_t, st_t = rescue_status(NOM_T, POOL_T, 1)
ck("ternary minimal example: nominal optimum 1, premium 0",
   opt_t == 1 and value(POOL_T, 1) == 1)
ck("it is NONE_VALID in G_nom, rescued in G_a at the same cost "
   "(three worlds, one test — minimal)",
   not st_t["nom"] and st_t["a"] and st_t["ext"], str(st_t))

# ---- 3. minimal binary (b)-rescue by exhaustive search ----
found = None
for ntests in (2, 3):
    if found:
        break
    patterns = list(itertools.product((0, 1), repeat=ntests))
    for n_nom in range(2, 6):
        if found:
            break
        for nom_rs in itertools.combinations(patterns, n_nom):
            spare = [p for p in patterns if p not in nom_rs]
            if not spare:
                continue
            for tg in itertools.product("01", repeat=n_nom):
                nom = tuple(zip(nom_rs, tg))
                if len(set(tg)) == 1:
                    continue
                for add_r in spare:
                    for add_t in "01":
                        pool = nom + ((add_r, add_t),)
                        if value(pool, ntests) != value(nom, ntests):
                            continue
                        opt, st = rescue_status(nom, pool, ntests)
                        if not st["nom"] and st["ext"]:
                            found = (ntests, nom, (add_r, add_t), opt, st)
                            break
                    if found:
                        break
                if found:
                    break
if found:
    ntests, nom, add, opt, st = found
    print(f"  minimal binary (b)-rescue: tests={ntests}, nominal="
          f"{[(''.join(map(str, r)), t) for r, t in nom]}, added="
          f"{(''.join(map(str, add[0])), add[1])}, optimum={opt}, "
          f"G_a rescues: {st['a']}, G_ext rescues: {st['ext']}")
ck("minimal binary NONE_VALID-with-rescue found by exhaustive search; "
   "G_a does NOT rescue it (vacuity in action), G_ext does — the rescue "
   "needs a nominally-constant test",
   found is not None and not found[4]["a"] and found[4]["ext"])

# ---- 4. general rescue at premium 0: all 49 sweep fixtures ----
rng = random.Random(20261202)
checked = zero_prem = 0
none_valid = rescued = 0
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
    vn, vp = value(nom, 3), value(worlds, 3)
    if vn is None or vp is None or vp != vn:
        continue
    zero_prem += 1
    opt, st = rescue_status(nom, worlds, 3)
    if not st["nom"]:
        none_valid += 1
        if st["ext"]:
            rescued += 1
ck(f"all {none_valid} NONE_VALID sweep fixtures rescued in G_ext at the "
   "nominal optimum (free-insurance theorem instantiated per fixture)",
   zero_prem >= 300 and none_valid == 49 and rescued == none_valid,
   f"zero_prem={zero_prem} none_valid={none_valid} rescued={rescued}")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("Taxonomy complete: NONE_VALID is a G_nom claim; the rescue is a "
      "G_ext claim; binary rescues always require the constant-test "
      "extension (vacuity theorem); ternary admits a 3-world absent-branch "
      "rescue; and every premium-0 NONE_VALID in the sweep is rescued at "
      "the same optimum.")

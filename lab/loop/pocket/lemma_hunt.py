#!/usr/bin/env python3
"""LEMMA-HUNT-01: sufficient-statistic search for the adaptive lower bound.

Target: the open bounty (forward forecast FWD-2) — a compact, human-readable
certificate for adaptive worst-case optimality, replacing per-belief DAGs.
Strategy here is the honest, bounded version: compute the exact value
function V(X) (remaining adaptive worst-case optimum) on every reachable
belief of the one-fault parity-144 fixture, then test mechanically whether
V factors through natural low-dimensional statistics sigma(X). Outcomes:
  - some sigma works  -> the human lemma is its (small) induced table, and
    local Bellman conditions on sigma-space form the compact certificate;
  - every sigma fails -> each failure gets a WITNESS PAIR (two beliefs,
    identical statistics, different values) — a mechanical obstruction
    report that tells all three labs exactly which invariants a future
    lemma must go beyond.
SCOPE (declared, per M-07 law): reachable beliefs of THIS fixture under the
informative-test / occurring-outcome grammar WITH STOP-AT-UNANIMITY
(V returns 0 on target-unanimous beliefs; informative continuations past
resolution are not enumerated — Codex's census label, adopted); raw-row
uniform measure nowhere used (V is worst-case); statistics listed
exhaustively below — "fails" means fails on this list, not that no
statistic exists. TWO FURTHER BOUNDARIES (Codex, 2026-12-02, adopted):
(1) this attacks VALUE-FUNCTION FACTORIZATION, a stronger/different task
than FWD-2's actual target (a hand-checkable proof of the budget-4
COVERAGE CLIFF) — the obstruction's bearing on FWD-2 is indirect;
(2) failed statistics do NOT lower-bound certificate size — any
"near-irreducibility" of the 458-node certificate is a hypothesis, not a
result of this file. Collision witnesses are exported as portable JSON
(rosters + reaching histories + independently recomputed values) so other
labs can inspect them without rerunning the search.
"""
import sys
from functools import lru_cache
from itertools import combinations

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


pb = lambda v: bin(v).count("1") % 2
Q = (2, 3, 5, 6, 8, 10, 12, 13)
NBITS = 8
WORLDS = []
for x in range(16):
    base = sum(pb(x & q) << i for i, q in enumerate(Q))
    for e in [0] + [1 << i for i in range(NBITS)]:
        WORLDS.append((base ^ e, str(x & 1), e == 0))  # transcript, target, clean?

ROOT = tuple(sorted((t, tg) for t, tg, _ in WORLDS))
CLEAN = {(sum(pb(x & q) << i for i, q in enumerate(Q)), str(x & 1))
         for x in range(16)}

values = {}


def V(X):
    if X in values:
        return values[X]
    tg = {t for _, t in X}
    if len(tg) == 1:
        values[X] = 0
        return 0
    best = None
    for i in range(NBITS):
        zero = tuple(p for p in X if not (p[0] >> i) & 1)
        one = tuple(p for p in X if (p[0] >> i) & 1)
        if not zero or not one:
            continue
        v = 1 + max(V(zero), V(one))
        if best is None or v < best:
            best = v
    values[X] = best
    return best


root_v = V(ROOT)
ck("DP reproduces: root value 7 over the reachable belief space",
   root_v == 7, str(root_v))
print(f"reachable beliefs: {len(values)}")

# ---- candidate statistics ----
def stats(X):
    n = len(X)
    n1 = sum(1 for _, t in X if t == "1")
    n0 = n - n1
    # active bits: positions still varying inside X
    varying = tuple(i for i in range(NBITS)
                    if len({(tr >> i) & 1 for tr, _ in X}) > 1)
    a = len(varying)
    # live witness pairs: opposite-target worlds at Hamming distance 1
    lw = 0
    mind = NBITS + 1
    items = list(X)
    for i1, (t1, g1) in enumerate(items):
        for t2, g2 in items[i1 + 1:]:
            if g1 != g2:
                d = bin(t1 ^ t2).count("1")
                mind = min(mind, d)
                if d == 1:
                    lw += 1
    # clean worlds remaining
    nc = sum(1 for p in X if p in CLEAN)
    return {"n": n, "targets": (min(n0, n1), max(n0, n1)), "active": a,
            "live_pairs": lw, "min_dist": mind, "clean": nc}


CANDIDATES = [
    ("size alone", lambda s: (s["n"],)),
    ("target split", lambda s: s["targets"]),
    ("size + active bits", lambda s: (s["n"], s["active"])),
    ("target split + active bits", lambda s: s["targets"] + (s["active"],)),
    ("split + active + live pairs",
     lambda s: s["targets"] + (s["active"], s["live_pairs"])),
    ("split + active + live + min-dist + clean",
     lambda s: s["targets"] + (s["active"], s["live_pairs"], s["min_dist"],
                               s["clean"])),
]

all_stats = {X: stats(X) for X in values}

# reaching histories: parent map from a fresh traversal so each witness
# belief ships with an acquisition path other labs can replay
parents = {ROOT: None}
stack = [ROOT]
while stack:
    X = stack.pop()
    if len({t for _, t in X}) == 1:
        continue
    for i in range(NBITS):
        zero = tuple(p for p in X if not (p[0] >> i) & 1)
        one = tuple(p for p in X if (p[0] >> i) & 1)
        if not zero or not one:
            continue
        for out, child in ((0, zero), (1, one)):
            if child not in parents:
                parents[child] = (X, i, out)
                stack.append(child)


def history(X):
    h = []
    while parents[X] is not None:
        X, i, out = parents[X]
        h.append({"bit": i, "outcome": out})
    return list(reversed(h))


print("\nSUFFICIENT-STATISTIC HUNT (does V factor through sigma?):")
results = {}
witness_export = []
for name, sig in CANDIDATES:
    buckets = {}
    witness = None
    for X, v in values.items():
        key = sig(all_stats[X])
        if key in buckets and buckets[key][1] != v:
            witness = (key, buckets[key], (X, v))
            break
        buckets.setdefault(key, (X, v))
    if witness:
        key, (X1, v1), (X2, v2) = witness
        results[name] = ("FAILS", key, v1, v2, len(buckets))
        print(f"  {name}: FAILS — sigma={key} maps to values {v1} and {v2}"
              f" (witness beliefs of sizes {len(X1)}/{len(X2)})")
        witness_export.append({
            "statistic": name, "sigma": list(key),
            "belief_1": {"worlds": [list(p) for p in X1], "value": v1,
                         "reaching_history": history(X1)},
            "belief_2": {"worlds": [list(p) for p in X2], "value": v2,
                         "reaching_history": history(X2)}})
    else:
        results[name] = ("WORKS", len(buckets))
        print(f"  {name}: WORKS — V is a function of sigma"
              f" ({len(buckets)} sigma-classes vs {len(values)} beliefs)")

# portable witness file: rosters + histories + independently recomputed
# values (fresh recursion, not the memo) so the collision checks locally
import json as _json


def v_fresh(X):
    tg = {t for _, t in X}
    if len(tg) == 1:
        return 0
    best = None
    for i in range(NBITS):
        zero = tuple(p for p in X if not (p[0] >> i) & 1)
        one = tuple(p for p in X if (p[0] >> i) & 1)
        if not zero or not one:
            continue
        v = 1 + max(v_fresh(zero), v_fresh(one))
        if best is None or v < best:
            best = v
    return best


for w in witness_export:
    for b in ("belief_1", "belief_2"):
        X = tuple(sorted((tr, tg) for tr, tg in
                         (tuple(p) for p in w[b]["worlds"])))
        w[b]["value_recomputed_fresh"] = v_fresh(X)
        assert w[b]["value_recomputed_fresh"] == w[b]["value"]
        # replay the reaching history from the root as an extra check
        Y = ROOT
        for step in w[b]["reaching_history"]:
            Y = tuple(p for p in Y
                      if ((p[0] >> step["bit"]) & 1) == step["outcome"])
        assert tuple(sorted(Y)) == X, "history does not reach the belief"
with open("lemma_hunt_witnesses.json", "w") as fh:
    _json.dump({"fixture": "one-fault parity-144",
                "grammar": "informative tests, occurring outcomes, "
                           "stop-at-unanimity",
                "note": "each collision: two beliefs, identical statistic, "
                        "different exact minimax values; histories replay "
                        "from the root; values recomputed by a fresh "
                        "recursion independent of the search memo",
                "collisions": witness_export}, fh, indent=1)
ck("portable witnesses exported with replayed histories and fresh-recursion "
   "value checks", len(witness_export) == 6)

worked = [n for n, r in results.items() if r[0] == "WORKS"]
if worked:
    # the lemma candidate: print the induced table for the finest working
    # sigma and verify local Bellman consistency on sigma-space
    name = worked[0]
    sig = dict(CANDIDATES)[name]
    table = {}
    for X, v in values.items():
        table[sig(all_stats[X])] = v
    print(f"\nLEMMA CANDIDATE: '{name}' — induced table has {len(table)} "
          f"rows (vs 4,673-ish beliefs); small enough to print by hand "
          f"iff <= ~40 rows: {'YES' if len(table) <= 40 else 'NO'}")
    ck("a sufficient statistic was found on the candidate list", True)
else:
    ck("OBSTRUCTION ESTABLISHED: none of the six natural statistics "
       "suffices — every candidate has a same-sigma different-value "
       "witness pair; a human lemma for this fixture must use an invariant "
       "beyond size, target split, active bits, live witness pairs, "
       "minimum opposite-target distance, and clean-world count",
       all(r[0] == "FAILS" for r in results.values()))

# ---- control: the selector fixture, where a statistic SHOULD work ----
SEL_WORLDS = tuple(sorted((s * 4 + a_ * 2 + b_, str(a_ if s == 0 else b_))
                          for s in (0, 1) for a_ in (0, 1) for b_ in (0, 1)))
sel_values = {}


def VS(X):
    if X in sel_values:
        return sel_values[X]
    tg = {t for _, t in X}
    if len(tg) == 1:
        sel_values[X] = 0
        return 0
    best = None
    for i in range(3):
        zero = tuple(p for p in X if not (p[0] >> i) & 1)
        one = tuple(p for p in X if (p[0] >> i) & 1)
        if not zero or not one:
            continue
        v = 1 + max(VS(zero), VS(one))
        if best is None or v < best:
            best = v
    sel_values[X] = best
    return best


ck("control: selector root value 2", VS(SEL_WORLDS) == 2)
# selector statistic: (target split, active bits)
sel_buckets = {}
sel_ok = True
for X, v in sel_values.items():
    n1 = sum(1 for _, t in X if t == "1")
    varying = sum(1 for i in range(3)
                  if len({(tr >> i) & 1 for tr, _ in X}) > 1)
    key = (min(n1, len(X) - n1), max(n1, len(X) - n1), varying)
    if key in sel_buckets and sel_buckets[key] != v:
        sel_ok = False
        break
    sel_buckets[key] = v
print(f"control: selector '(split, active)' statistic "
      f"{'WORKS' if sel_ok else 'FAILS'} ({len(sel_buckets)} classes)")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("LEMMA-HUNT-01 complete; see results above. Scope: this fixture's "
      "reachable beliefs, this statistic list — an obstruction here guides "
      "the lemma, it does not forbid one.")

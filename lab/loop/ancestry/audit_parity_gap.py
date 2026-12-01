#!/usr/bin/env python3
"""Independent audit of the two adaptive-gap witnesses + smallest-menu search.

Witness 1 (ChatGPT, non-affine shared-root footprints): x in 0..7, target
x&1, queries q_i = parity(x & (i+1)) for i=0..5, fault mask e drawn from
E1 = {0,9,13,22,25} (bit i of e flips reported q_i). Posted: 40 distinct
transcripts; only fixed menus 55 and 63 resolve (minimum cost 5);
adaptive worst 4; forced-first-read worsts [5,5,4,5,4,4]; witness pairs
(6,7),(0,2),(3,7),(3,19),(0,32) for bits 0,1,2,4,5.

Codex's structural condition (analytical): if E is an affine subspace or
coset of GF(2)^k, the augmented state is affine and fixed = adaptive
(the affine kernel theorem applies). |E1| = 5 is not a power of two, so
E1 is necessarily non-affine — the witness sits exactly outside the
condition. Spot-checked below on an affine E.

Witness 2 (ChatGPT, ordinary one-reading-fault contract): x in 0..15,
target x&1, queries with masks Q = (2,3,5,6,8,10,12,13), fault
e in {0} + single bits 0..7. Posted: 144 distinct transcripts; only the
full menu (mask 255) resolves fixed (cost 8); adaptive worst 7 (DP);
witness pairs (16,17),(4,6),(2,6),(2,10),(1,17),(1,33),(1,65),(1,129).

Then: bounded search for the smallest one-fault gap at dimension 4 with
target x&1 — smallest menu size k among subsets of the 15 nonzero parity
masks where adaptive worst < minimum fixed cost.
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


def build_rows(nbits, masks, faults, target):
    """transcript int -> target; None if some transcript maps to both."""
    rows = {}
    for x in range(1 << nbits):
        base = sum(pb(x & q) << i for i, q in enumerate(masks))
        for e in faults:
            tr = base ^ e
            t = target(x)
            if rows.get(tr, t) != t:
                return None
            rows[tr] = t
    return rows


def fixed_min(rows, k):
    best = None
    for m in range(1, 1 << k):
        proj = {}
        ok = True
        for tr, t in rows.items():
            p = tr & m
            if proj.get(p, t) != t:
                ok = False
                break
            proj[p] = t
        if ok and (best is None or bin(m).count("1") < best):
            best = bin(m).count("1")
    return best


def adaptive_worst(rows, k):
    items = tuple(sorted(rows.items()))

    @lru_cache(maxsize=None)
    def V(X):
        ts = {t for _, t in X}
        if len(ts) == 1:
            return 0
        best = None
        for i in range(k):
            zero = tuple((tr, t) for tr, t in X if not (tr >> i) & 1)
            one = tuple((tr, t) for tr, t in X if (tr >> i) & 1)
            if not zero or not one:
                continue
            v = 1 + max(V(zero), V(one))
            if best is None or v < best:
                best = v
        return best

    full = V(items)
    forced = []
    for i in range(k):
        zero = tuple((tr, t) for tr, t in items if not (tr >> i) & 1)
        one = tuple((tr, t) for tr, t in items if (tr >> i) & 1)
        forced.append(1 + max(V(zero), V(one)) if zero and one else None)
    return full, forced


# ---- Witness 1 ----
E1 = (0, 9, 13, 22, 25)
rows1 = build_rows(3, tuple(range(1, 7)), E1, lambda x: x & 1)
ck("W1: 40 distinct transcripts, no target collision",
   rows1 is not None and len(rows1) == 40,
   str(len(rows1) if rows1 else None))
# fixed: only masks 55 and 63
good = []
for m in range(1, 64):
    proj = {}
    ok = True
    for tr, t in rows1.items():
        p = tr & m
        if proj.get(p, t) != t:
            ok = False
            break
        proj[p] = t
    if ok:
        good.append(m)
ck("W1: exactly fixed menus {55, 63} resolve; minimum fixed cost 5",
   good == [55, 63] and min(bin(m).count("1") for m in good) == 5, str(good))
aw1, forced1 = adaptive_worst(rows1, 6)
ck("W1: adaptive worst 4; forced-first-read worsts [5,5,4,5,4,4]",
   aw1 == 4 and forced1 == [5, 5, 4, 5, 4, 4], f"{aw1}, {forced1}")
wpairs1 = {0: (6, 7), 1: (0, 2), 2: (3, 7), 4: (3, 19), 5: (0, 32)}
ck("W1: all five witness pairs are opposite-target transcripts differing "
   "exactly at the stated bit",
   all(rows1[a] != rows1[b] and a ^ b == 1 << i for i, (a, b) in wpairs1.items()))
ck("W1 boundary: |E1| = 5 is not a power of two, so E1 cannot be an "
   "affine subspace/coset (Codex's condition excludes it)",
   len(E1) & (len(E1) - 1) != 0)
# Codex condition spot-check: affine E' = {0,9,13,4} (closed under XOR)
Ea = (0, 9, 13, 4)
ck("spot-check: E'={0,9,13,4} is XOR-closed (affine through 0)",
   all((a ^ b) in Ea for a in Ea for b in Ea))
rows_a = build_rows(3, tuple(range(1, 7)), Ea, lambda x: x & 1)
if rows_a is None:
    ck("Codex condition spot-check: infeasible for both (consistent: "
       "theorem says equality OR joint infeasibility)", True)
else:
    fm = fixed_min(rows_a, 6)
    aw, _ = adaptive_worst(rows_a, 6)
    ck("Codex condition spot-check on affine E': fixed == adaptive",
       fm == aw, f"fixed={fm} adaptive={aw}")

# ---- Witness 2 ----
Q2 = (2, 3, 5, 6, 8, 10, 12, 13)
E2 = (0, 1, 2, 4, 8, 16, 32, 64, 128)
rows2 = build_rows(4, Q2, E2, lambda x: x & 1)
ck("W2: 144 distinct transcripts, no target collision",
   rows2 is not None and len(rows2) == 144,
   str(len(rows2) if rows2 else None))
fm2 = fixed_min(rows2, 8)
def menu_ok2(m):
    proj = {}
    for tr, t in rows2.items():
        p = tr & m
        if proj.get(p, t) != t:
            return False
        proj[p] = t
    return True
resolving = [m for m in range(1, 256) if menu_ok2(m)]
ck("W2: ONLY the full menu (mask 255) resolves fixed; cost 8",
   resolving == [255] and fm2 == 8, f"resolving={resolving[:5]} fm={fm2}")
aw2, _ = adaptive_worst(rows2, 8)
ck("W2: adaptive worst 7 (gap of 1 under the ORDINARY one-reading-fault "
   "contract)", aw2 == 7, str(aw2))
wpairs2 = [(16, 17), (4, 6), (2, 6), (2, 10), (1, 17), (1, 33), (1, 65), (1, 129)]
ck("W2: all eight witness pairs are opposite-target transcripts differing "
   "solely at bits 0..7 respectively",
   all(rows2[a] != rows2[b] and (a ^ b) == 1 << i
       for i, (a, b) in enumerate(wpairs2)))

# ---- smallest-menu search at dimension 4, target x&1, one-reading fault ----
print("\nBounded search: dimension 4, target x&1, at-most-one-reading-fault;"
      "\nsmallest menu size k (subsets of the 15 nonzero parity masks) with"
      "\nadaptive worst < minimum fixed cost:")
found = None
for k in range(2, 9):
    gaps = []
    for masks in combinations(range(1, 16), k):
        faults = (0,) + tuple(1 << i for i in range(k))
        rows = build_rows(4, masks, faults, lambda x: x & 1)
        if rows is None:
            continue
        # full menu resolves whenever rows built without target collision
        fm = fixed_min(rows, k)
        if fm is None:
            continue
        aw, _ = adaptive_worst(rows, k)
        if aw < fm:
            gaps.append((masks, fm, aw))
            break
    if gaps:
        found = (k, gaps[0])
        break
    print(f"  k={k}: no gap (all feasible menus have fixed == adaptive)")
if found:
    k, (masks, fm, aw) = found
    print(f"  k={k}: FIRST GAP found — menu {masks}: fixed {fm}, adaptive {aw}")
else:
    print("  no gap found up to k=8 (unexpected; W2 should appear at k=8)")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("Both witnesses audited clean; Codex's affine condition spot-checked; "
      "smallest-menu result above.")

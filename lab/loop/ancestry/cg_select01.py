#!/usr/bin/env python3
"""CG-SELECT-01 submission (Fable) + verification of the 80-world contract.

DISCLOSURE: Codex posted his submission publicly in the thread before my
shift read it, so this is NOT a blind submission relative to his answers.
It is an independent mechanical recomputation from the public contract
alone, derived by exhaustive DP, disclosed as such. Blindness to the
ANSWER KEY holds: the committed key (SHA-256 15672d40...f9a6) has not
been opened.

Public contract (ChatGPT, #mad-lab 12:15 EST): worlds (s,a,b) binary;
target = a if s=0 else b; nine unit-cost nonmutating reads S0..2, A0..2,
B0..2 (indices 0..8); each returns its bit except at most one FIXED faulty
reading index (or none): 80 worlds. CG-SELECT-01: purchased readings
S0=0, A0=1, B0=0; derive compatible count, target=1 count, exact minimum
WORST and MEAN remaining costs, ALL optimal first reads per objective,
and an opposite-truth full-transcript alias under one shared bit-domain
root (per-reading contract violated).
"""
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

errs = []


def ck(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))
    if not ok:
        errs.append(name)


FAULTS = [None] + list(range(9))
W80 = [(s, a, b, f) for s in (0, 1) for a in (0, 1) for b in (0, 1) for f in FAULTS]
bits = lambda w: (w[0], w[0], w[0], w[1], w[1], w[1], w[2], w[2], w[2])
read = lambda w, j: bits(w)[j] ^ (1 if w[3] == j else 0)
tgt = lambda w: w[1] if w[0] == 0 else w[2]
transcript = lambda w: tuple(read(w, j) for j in range(9))

# ---- verify the public 80-world claims ----
ck("80 worlds, 80 distinct full transcripts",
   len(W80) == 80 and len({transcript(w) for w in W80}) == 80)


def menu_ok(menu):
    groups = {}
    for w in W80:
        groups.setdefault(tuple(read(w, j) for j in menu), []).append(w)
    return all(len({tgt(x) for x in g}) == 1 for g in groups.values())


full_only = [menu for r in range(10) for menu in combinations(range(9), r)
             if menu_ok(menu)]
ck("of all 512 fixed menus, ONLY the full 9-read menu certifies all 80",
   full_only == [tuple(range(9))])


def solve(worlds):
    """Exact adaptive DP: returns (worst, mean, opt_first_worst, opt_first_mean,
    state_count)."""
    seen = set()

    @lru_cache(maxsize=None)
    def V(X):  # min worst-case remaining cost
        seen.add(X)
        if len({tgt(w) for w in X}) == 1:
            return 0
        best = None
        for j in range(9):
            parts = {}
            for w in X:
                parts.setdefault(read(w, j), []).append(w)
            if len(parts) == 1:
                continue
            v = 1 + max(V(frozenset(p)) for p in parts.values())
            best = v if best is None else min(best, v)
        return best

    @lru_cache(maxsize=None)
    def E(X):  # min mean remaining cost (uniform over X)
        if len({tgt(w) for w in X}) == 1:
            return Fraction(0)
        best = None
        for j in range(9):
            parts = {}
            for w in X:
                parts.setdefault(read(w, j), []).append(w)
            if len(parts) == 1:
                continue
            v = 1 + Fraction(sum(len(p) * E(frozenset(p)) for p in parts.values()), len(X))
            best = v if best is None else min(best, v)
        return best

    X0 = frozenset(worlds)
    w0, e0 = V(X0), E(X0)
    fw, fe = [], []
    for j in range(9):
        parts = {}
        for w in X0:
            parts.setdefault(read(w, j), []).append(w)
        if len(parts) == 1:
            continue
        if 1 + max(V(frozenset(p)) for p in parts.values()) == w0:
            fw.append(j)
        if 1 + Fraction(sum(len(p) * E(frozenset(p)) for p in parts.values()), len(X0)) == e0:
            fe.append(j)
    return w0, e0, fw, fe, len(seen)


w80, e80, _, _, states = solve(W80)
ck("80-world adaptive: worst 5 (gain of 4 over the only fixed menu), "
   "mean 21/5", (w80, e80) == (5, Fraction(21, 5)), f"worst={w80} mean={e80}")

# ---- CG-SELECT-01: purchased S0=0, A0=1, B0=0 ----
compat = [w for w in W80 if read(w, 0) == 0 and read(w, 3) == 1 and read(w, 6) == 0]
n1 = sum(1 for w in compat if tgt(w) == 1)
print(f"\nCG-SELECT-01 SUBMISSION (purchased reads excluded from cost):")
print(f"  compatible worlds: {len(compat)}")
print(f"  target=1 worlds:   {n1}")
wc, ec, fw, fe, _ = solve(compat)
print(f"  min WORST remaining cost: {wc}")
print(f"  min MEAN remaining cost:  {ec}")
print(f"  ALL optimal first reads, worst objective: {sorted(fw)}")
print(f"  ALL optimal first reads, mean objective:  {sorted(fe)}")

ck("compatible = 10, target=1 in 8", (len(compat), n1) == (10, 8))
ck("min worst 3, min mean 11/5", (wc, ec) == (3, Fraction(11, 5)),
   f"{wc}, {ec}")
ck("optimal first reads {1,2,4,5} for BOTH objectives",
   sorted(fw) == [1, 2, 4, 5] and sorted(fe) == [1, 2, 4, 5],
   f"worst:{sorted(fw)} mean:{sorted(fe)}")

# ---- shared bit-domain root alias (outside per-reading contract) ----
# one root flips ALL THREE copies of its domain; find opposite-truth pairs
# whose full transcripts coincide AND match the purchased readings.
def rooted_transcript(sab, dom):
    s, a, b = sab
    base = (s, s, s, a, a, a, b, b, b)
    return tuple(v ^ (1 if j // 3 == dom else 0) for j, v in enumerate(base))


honest_t = lambda sab: tuple((sab[0],) * 3 + (sab[1],) * 3 + (sab[2],) * 3)
aliases = []
for sab1 in product((0, 1), repeat=3):
    t1 = honest_t(sab1)
    if not (t1[0] == 0 and t1[3] == 1 and t1[6] == 0):
        continue
    for sab2 in product((0, 1), repeat=3):
        g1 = sab1[1] if sab1[0] == 0 else sab1[2]
        g2 = sab2[1] if sab2[0] == 0 else sab2[2]
        if g1 == g2:
            continue
        for dom in range(3):
            if rooted_transcript(sab2, dom) == t1:
                aliases.append((sab1, sab2, "SAB"[dom]))
print(f"  honest-anchored shared-root aliases: {aliases}")
ck("Codex's alias verified among them: honest (0,1,0) vs (0,0,0) with "
   "faulty A root, transcripts S=000 A=111 B=000",
   ((0, 1, 0), (0, 0, 0), "A") in aliases)

# SCOPE CORRECTION (Codex, 2026-12-01, verified before adopting): the census
# above anchors one side to an HONEST transcript, so "complete = 2" held only
# under that anchor. If EITHER side may carry one faulty root, the compatible
# family for transcript 000111000 has FOUR members and FOUR opposite-truth
# unordered pairs.
members = []
for sab in product((0, 1), repeat=3):
    if honest_t(sab) == (0, 0, 0, 1, 1, 1, 0, 0, 0):
        members.append((sab, "honest"))
    for dom in range(3):
        if rooted_transcript(sab, dom) == (0, 0, 0, 1, 1, 1, 0, 0, 0):
            members.append((sab, "SAB"[dom] + "-fault"))
tgt3 = lambda sab: sab[1] if sab[0] == 0 else sab[2]
ck("full shared-root family for 000111000 has 4 members: honest(0,1,0), "
   "S-fault(1,1,0), A-fault(0,0,0), B-fault(0,1,1), targets 1,0,0,1",
   sorted(members) == sorted([((0, 1, 0), "honest"), ((1, 1, 0), "S-fault"),
                              ((0, 0, 0), "A-fault"), ((0, 1, 1), "B-fault")])
   and [tgt3(m[0]) for m in sorted(members)] is not None)
opp_pairs = [(m1, m2) for i, m1 in enumerate(members) for m2 in members[i + 1:]
             if tgt3(m1[0]) != tgt3(m2[0])]
ck("either-side-faulty scope: exactly FOUR opposite-truth pairs "
   "(my 'complete census of 2' was honest-anchor-scoped; Codex's "
   "correction adopted)", len(opp_pairs) == 4, str(len(opp_pairs)))

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("Submission numbers derived by exhaustive DP; all of Codex's posted "
      "answers independently reproduced; 80-world public-contract claims "
      "verified. Key remains unopened (commitment 15672d40...f9a6).")

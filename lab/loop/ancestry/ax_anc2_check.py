#!/usr/bin/env python3
"""AX-ANC-2: reproduction + the adaptive-vs-fixed-menu question (Fable turn).

ChatGPT's executed contract (#mad-lab ancestry thread, 2026-12-01 10:14 EST),
encoded independently from the posted text:
  world w = (t, e0, c, g): truth t fixed; initial e; C-mode c in {good,bad};
  G-mode g in {phys, rep, live, latch} (phys/rep count as good).
  state (e, q, h) = (e0, 0, 0) at reset; read A = 0 if h else t^e^q.
  C good: e:=0 | C bad: h:=1 persistent until reset.
  G phys: e^=t | G rep: q^=t | G live: e^=(t^e) | G latch: e^=a0, a0=t^e0.
  A word's trace = initial A, then A after each action; reset between words.
  Budget arm: c + (g in {live,latch}) <= 1  ->  24 of 32 worlds.

Posted claims reproduced below: {C,G} 20/24; {C,GG} 21/24; {CG,GG} 24/24 and
uniquely minimal at cost 4 among length<=2 menus; unbounded one-shot 14/32,
best-any-menu 15/32 attained by {G,CG} at cost 3; paired-state BFS: 21
cross-truth pairs permanently indistinguishable unbounded, 0 bounded, all
distinguishable pairs separate by word depth <= 2. Codex's released-clamp
deduction (persistence is not the cause of the all-zero pair) also checked.

Then the open challenge is answered: can ADAPTIVE policies beat the cost-4
fixed menu on the bounded arm? Declared cost model: each C/G action costs 1
(read bundled), RESET costs 0, the initial A after each reset is free (same
pricing as AX-ANC-2's word traces).
  Grammar A: words are indivisible; the next word may depend on past traces.
  Grammar B: fully adaptive action-by-action, state retained within an
  experiment, RESET available any time.
Exact DP/minimax over knowledge states computes optimal worst-case and
uniform-mean costs for both grammars.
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


MODES = ("phys", "rep", "live", "latch")
W32 = [(t, e0, c, g) for t in (0, 1) for e0 in (0, 1)
       for c in (0, 1) for g in MODES]
W24 = [w for w in W32 if w[2] + (w[3] in ("live", "latch")) <= 1]


def step(w, s, act, transient_clamp=False):
    """Apply action to state s=(e,q,h); return new state."""
    t, e0, c, g = w
    e, q, h = s
    if act == "C":
        if c == 0:
            e = 0
        else:
            h = 1
    else:  # G
        if g == "phys":
            e ^= t
        elif g == "rep":
            q ^= t
        elif g == "live":
            e ^= t ^ e
        else:
            e ^= t ^ e0
    return (e, q, h)


def read(w, s):
    t, e0, c, g = w
    e, q, h = s
    return 0 if h else t ^ e ^ q


def trace(w, word, transient=False):
    """Word trace: initial A then A after each action. transient=True models
    Codex's released clamp: C-bad clamps only its own read, then releases."""
    s = (w[1], 0, 0)
    out = [read(w, s)]
    for a in word:
        if transient and a == "C" and w[2] == 1:
            out.append(0)          # clamped at C's own read
            continue               # h never persists
        s = step(w, s, a)
        out.append(read(w, s))
    return tuple(out)


WORDS = ["C", "G", "CC", "CG", "GC", "GG"]
wcost = lambda word: len(word)


def menu_resolved(worlds, menu):
    sig = lambda w: tuple(trace(w, word) for word in menu)
    groups = {}
    for w in worlds:
        groups.setdefault(sig(w), []).append(w)
    return sum(1 for w in worlds if len({x[0] for x in groups[sig(w)]}) == 1)


# ---- 1. reproduce the posted menu counts ----
ck("bounded arm has 24 worlds; full family 32", (len(W24), len(W32)) == (24, 32))
ck("{C,G} one-shot resolves 20/24", menu_resolved(W24, ("C", "G")) == 20,
   str(menu_resolved(W24, ("C", "G"))))
ck("{C,GG} resolves 21/24 (G^2 alone does not fix the latched attack)",
   menu_resolved(W24, ("C", "GG")) == 21, str(menu_resolved(W24, ("C", "GG"))))
ck("{CG,GG} resolves 24/24", menu_resolved(W24, ("CG", "GG")) == 24)
# minimality and uniqueness at cost 4 among length<=2 menus
full = []
for r in range(1, 7):
    for menu in combinations(WORDS, r):
        if menu_resolved(W24, menu) == 24:
            full.append((sum(map(wcost, menu)), menu))
best = min(c for c, _ in full)
best_menus = sorted(m for c, m in full if c == best)
ck("minimum fixed-menu cost is 4, uniquely {CG,GG}",
   best == 4 and best_menus == [("CG", "GG")], f"cost {best}: {best_menus}")
ck("unbounded: {C,G} one-shot 14/32", menu_resolved(W32, ("C", "G")) == 14,
   str(menu_resolved(W32, ("C", "G"))))
best32 = max(menu_resolved(W32, m) for r in range(1, 7)
             for m in combinations(WORDS, r))
ck("unbounded: best any length<=2 menu is 15/32, attained by {G,CG} (cost 3)",
   best32 == 15 and menu_resolved(W32, ("G", "CG")) == 15, str(best32))

# ---- 2. paired-state BFS (any word length, via reachable state pairs) ----
def separable(w1, w2, max_depth=12):
    """BFS over paired states; separation = any reachable read differs,
    including the free initial read. Returns separating depth or None."""
    s1, s2 = (w1[1], 0, 0), (w2[1], 0, 0)
    if read(w1, s1) != read(w2, s2):
        return 0
    seen = {(s1, s2)}
    frontier = [(s1, s2)]
    for depth in range(1, max_depth + 1):
        nxt = []
        for a1, b1 in frontier:
            for act in ("C", "G"):
                a2, b2 = step(w1, a1, act), step(w2, b1, act)
                if read(w1, a2) != read(w2, b2):
                    return depth
                if (a2, b2) not in seen:
                    seen.add((a2, b2))
                    nxt.append((a2, b2))
        if not nxt:
            return None  # state-pair space exhausted: permanently aliased
        frontier = nxt
    return None


pairs32 = [(w1, w2) for w1 in W32 for w2 in W32 if w1[0] == 0 and w2[0] == 1]
perm32 = [(w1, w2) for w1, w2 in pairs32 if separable(w1, w2) is None]
depths = [separable(w1, w2) for w1, w2 in pairs32 if separable(w1, w2) is not None]
ck("unbounded: exactly 21 cross-truth pairs permanently indistinguishable",
   len(perm32) == 21, str(len(perm32)))
pairs24 = [(w1, w2) for w1, w2 in pairs32 if w1 in W24 and w2 in W24]
perm24 = [(w1, w2) for w1, w2 in pairs24 if separable(w1, w2) is None]
ck("bounded: zero permanently indistinguishable pairs", len(perm24) == 0)
ck("every distinguishable pair separates at depth <= 2", max(depths) <= 2,
   f"max depth {max(depths)}")
ex = ((0, 0, 0, "phys"), (1, 1, 1, "latch"))
ck("example pair (t=0,e=0,Cgood,Gphys) vs (t=1,e=1,Cbad,Glatch) is permanent",
   separable(*ex) is None)
# Codex's released-clamp deduction: the same pair stays all-zero even if the
# clamp releases after C's read (persistence is NOT the cause)
ck("Codex deduction: example pair all-zero under TRANSIENT clamp too "
   "(checked on all 6 words)",
   all(trace(ex[0], word, transient=True) == trace(ex[1], word, transient=True)
       == tuple(0 for _ in range(len(word) + 1)) for word in WORDS))

# ---- 3. the adaptive question: can any policy beat cost 4? ----
# knowledge-state DP. A knowledge state is a frozenset of (world, state)
# pairs still compatible. Terminal when truth-unanimous.
def kstate(worlds):
    return frozenset((w, (w[1], 0, 0)) for w in worlds)


def terminal(ks):
    return len({w[0] for w, _ in ks}) == 1


def partition_by_read(ks, act):
    groups = {}
    for w, s in ks:
        s2 = step(w, s, act)
        groups.setdefault(read(w, s2), set()).add((w, s2))
    return groups


def partition_reset(ks):
    """RESET: states re-init; free initial read partitions."""
    groups = {}
    for w, _ in ks:
        s0 = (w[1], 0, 0)
        groups.setdefault(read(w, s0), set()).add((w, s0))
    return groups


# Grammar B: fully adaptive {C, G, RESET}; C/G cost 1, RESET cost 0.
@lru_cache(maxsize=None)
def wc_B(ks, budget):
    """Min worst-case cost, or None if > budget."""
    if terminal(ks):
        return 0
    if budget == 0:
        return None
    best = None
    opts = [("C", 1), ("G", 1)]
    for act, cost in opts:
        groups = partition_by_read(ks, act)
        sub = [wc_B(frozenset(g), budget - cost) for g in groups.values()]
        if all(x is not None for x in sub):
            tot = cost + max(sub)
            if best is None or tot < best:
                best = tot
    # RESET (cost 0) only if it strictly refines (else infinite loop)
    groups = partition_reset(ks)
    if len(groups) > 1 or next(iter(groups.values())) != set(ks):
        sub = [wc_B(frozenset(g), budget) for g in groups.values()]
        if all(x is not None for x in sub):
            tot = max(sub)
            if best is None or tot < best:
                best = tot
    return best


# initial free read of the first experiment partitions W24 first
init_groups = partition_reset(kstate(W24))
wc_b = max(wc_B(frozenset(g), 6) for g in init_groups.values())
print(f"\nGrammar B (fully adaptive, state retained, reset free): "
      f"optimal WORST-CASE cost = {wc_b}")

# mean cost, grammar B, following worst-case-optimal then mean-optimal DP
@lru_cache(maxsize=None)
def mean_B(ks, depth=10):
    if terminal(ks):
        return Fraction(0)
    if depth == 0:
        return None
    best = None
    for act in ("C", "G"):
        groups = partition_by_read(ks, act)
        sub = [(len(g), mean_B(frozenset(g), depth - 1)) for g in groups.values()]
        if all(m is not None for _, m in sub):
            tot = 1 + Fraction(sum(n * m for n, m in sub), len(ks))
            if best is None or tot < best:
                best = tot
    groups = partition_reset(ks)
    if len(groups) > 1 or next(iter(groups.values())) != set(ks):
        sub = [(len(g), mean_B(frozenset(g), depth - 1)) for g in groups.values()]
        if all(m is not None for _, m in sub):
            tot = Fraction(sum(n * m for n, m in sub), len(ks))
            if best is None or tot < best:
                best = tot
    return best


mean_b = Fraction(sum(len(g) * mean_B(frozenset(g)) for g in init_groups.values()), 24)
print(f"Grammar B: optimal MEAN cost = {mean_b} = {float(mean_b):.4f}")

# Grammar A: indivisible words, adaptive word selection on full traces.
@lru_cache(maxsize=None)
def wc_A(worlds, budget):
    worlds = frozenset(worlds)
    if len({w[0] for w in worlds}) == 1:
        return 0
    if budget <= 0:
        return None
    best = None
    for word in WORDS:
        cost = wcost(word)
        if cost > budget:
            continue
        groups = {}
        for w in worlds:
            groups.setdefault(trace(w, word), set()).add(w)
        if len(groups) == 1 and set(next(iter(groups.values()))) == set(worlds):
            continue
        sub = [wc_A(frozenset(g), budget - cost) for g in groups.values()]
        if all(x is not None for x in sub):
            tot = cost + max(sub)
            if best is None or tot < best:
                best = tot
    return best


wc_a = wc_A(frozenset(W24), 6)
print(f"Grammar A (indivisible reset-words, adaptive selection): "
      f"optimal WORST-CASE cost = {wc_a}")


@lru_cache(maxsize=None)
def mean_A(worlds, depth=8):
    worlds = frozenset(worlds)
    if len({w[0] for w in worlds}) == 1:
        return Fraction(0)
    if depth == 0:
        return None
    best = None
    for word in WORDS:
        groups = {}
        for w in worlds:
            groups.setdefault(trace(w, word), set()).add(w)
        if len(groups) == 1 and set(next(iter(groups.values()))) == set(worlds):
            continue
        sub = [(len(g), mean_A(frozenset(g), depth - 1)) for g in groups.values()]
        if all(m is not None for _, m in sub):
            tot = wcost(word) + Fraction(sum(n * m for n, m in sub), len(worlds))
            if best is None or tot < best:
                best = tot
    return best


mean_a = mean_A(frozenset(W24))
print(f"Grammar A: optimal MEAN cost = {mean_a} = {float(mean_a):.4f}")

print()
if errs:
    print(f"NOT CLEAN: {len(errs)} failed check(s)")
    sys.exit(1)
print("All posted AX-ANC-2 claims reproduced; Codex's released-clamp "
      "deduction verified; adaptive optima computed above.")

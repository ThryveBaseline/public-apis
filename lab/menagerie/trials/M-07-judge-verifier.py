#!/usr/bin/env python3
"""M-07 JUDGE: independent reproduction. No code shared with coverage.py or
the witness driver — own adaptive DP (frozenset memo), own fixed-menu
enumerator, own greedy per the declared rule, own sweeps."""
import itertools
from functools import lru_cache

OK = True
def chk(name, ok, detail=""):
    global OK
    print(("JPASS " if ok else "JFAIL ") + name + (f"  [{detail}]" if detail else ""))
    OK = OK and ok

# ---------- independent machinery ----------
def adaptive_cov(worlds, tests, budget):
    """worlds: tuple of (world, target); tests: (name, cost, fn). My own DP."""
    tests = tuple(tests)
    memo = {}
    def rec(ws, b):
        key = (ws, b)
        if key in memo:
            return memo[key]
        targets = {t for _, t in ws}
        if len(targets) == 1:
            memo[key] = len(ws)
            return len(ws)
        best = 0
        for name, cost, fn in tests:
            if cost > b:
                continue
            buckets = {}
            for w, t in ws:
                buckets.setdefault(fn(w), []).append((w, t))
            if len(buckets) < 2:
                continue  # uninformative
            tot = sum(rec(tuple(sorted(v)), b - cost) for v in buckets.values())
            best = max(best, tot)
        memo[key] = best
        return best
    return rec(tuple(sorted(worlds)), budget)

def menu_cert_set(worlds, tests, idxs):
    sig = {}
    for w, t in worlds:
        s = tuple(tests[i][2](w) for i in idxs)
        sig.setdefault(s, []).append((w, t))
    out = set()
    for grp in sig.values():
        if len({t for _, t in grp}) == 1:
            out |= {w for w, _ in grp}
    return out

def fixed_best(worlds, tests, budget):
    n = len(tests)
    best = 0
    for r in range(n + 1):
        for idxs in itertools.combinations(range(n), r):
            if sum(tests[i][1] for i in idxs) > budget:
                continue
            best = max(best, len(menu_cert_set(worlds, tests, idxs)))
    return best

def greedy(worlds, tests, b):
    """Declared rule: affordable test maximizing immediate certified mass,
    ties by name (names here are list-ordered t0<t1<t2); recurse per child."""
    ws = tuple(sorted(worlds))
    if len({t for _, t in ws}) == 1:
        return len(ws)
    if b <= 0:
        return 0
    cand = []
    for name, cost, fn in tests:
        if cost > b:
            continue
        buckets = {}
        for w, t in ws:
            buckets.setdefault(fn(w), []).append((w, t))
        if len(buckets) < 2:
            continue
        gain = sum(len(v) for v in buckets.values() if len({t for _, t in v}) == 1)
        cand.append((-gain, name, cost, fn, buckets))
    if not cand:
        return 0
    cand.sort(key=lambda c: (c[0], c[1]))
    _, name, cost, fn, buckets = cand[0]
    return sum(greedy(tuple(sorted(v)), tests, b - cost) for v in buckets.values())

# ---------- 1. headline curves ----------
flx_worlds = []
for x in range(8):
    for bb in (-1, 0, 1):
        flx_worlds.append(((x, bb),
                           f"C1={'T' if x > 7 - x else 'F'},C2={'T' if x >= 5 else 'F'}"))
flx_tests = [("A", 1, lambda w: w[0] + w[1]), ("B", 1, lambda w: 7 - w[0] + w[1]),
             ("CAL", 2, lambda w: w[1]), ("EXACT_A", 4, lambda w: w[0])]
fa = [adaptive_cov(flx_worlds, flx_tests, b) for b in range(3)]
ff = [fixed_best(flx_worlds, flx_tests, b) for b in range(3)]
chk("FLX-01 adaptive [0,15,24], fixed [0,15,24]", fa == [0, 15, 24] and ff == [0, 15, 24], f"{fa} {ff}")

sel_worlds = [((s, a, b2), str(a if s == 0 else b2))
              for s, a, b2 in itertools.product((0, 1), repeat=3)]
sel_tests = [("S", 1, lambda w: w[0]), ("A", 1, lambda w: w[1]), ("B", 1, lambda w: w[2])]
sa = [adaptive_cov(sel_worlds, sel_tests, b) for b in range(4)]
sf = [fixed_best(sel_worlds, sel_tests, b) for b in range(4)]
chk("selector adaptive [0,0,8,8], fixed [0,0,4,8]", sa == [0, 0, 8, 8] and sf == [0, 0, 4, 8], f"{sa} {sf}")
chk("selector two summits: adaptive opt 2, fixed opt 3",
    min(b for b, v in enumerate(sa) if v == 8) == 2 and min(b for b, v in enumerate(sf) if v == 8) == 3)
chk("strictly below adaptive summit: identical curves [0,0]; sole separated budget 2 IS the adaptive summit",
    sa[:2] == sf[:2] == [0, 0] and sa[2] == 8 and sf[2] == 4 and sa[2] == 2 * sf[2])

pb = lambda v: bin(v).count("1") % 2
Q = (2, 3, 5, 6, 8, 10, 12, 13)
par_worlds = []
for x in range(16):
    for e in [0] + [1 << i for i in range(8)]:
        tr = sum(pb(x & q) << i for i, q in enumerate(Q)) ^ e
        par_worlds.append((tr, str(x & 1)))
par_tests = [(f"q{i}", 1, (lambda i: lambda w: (w >> i) & 1)(i)) for i in range(8)]
pa = [adaptive_cov(par_worlds, par_tests, b) for b in range(9)]
pf = [fixed_best(par_worlds, par_tests, b) for b in range(9)]
chk("parity-144 adaptive [0,0,0,0,80,80,112,144,144]", pa == [0, 0, 0, 0, 80, 80, 112, 144, 144], f"{pa}")
chk("parity-144 fixed    [0,0,0,0,80,80,96,112,144]", pf == [0, 0, 0, 0, 80, 80, 96, 112, 144], f"{pf}")
chk("strict advantage exactly at budgets {6,7}", [b for b in range(9) if pa[b] > pf[b]] == [6, 7])

aff_worlds = [(x, str(x & 1)) for x in range(8)]
aff_tests = [(f"m{m}", 1, (lambda m: lambda x: pb(x & m))(m)) for m in (3, 2, 5)]
aa = [adaptive_cov(aff_worlds, aff_tests, b) for b in range(3)]
af = [fixed_best(aff_worlds, aff_tests, b) for b in range(3)]
aff2_tests = [(f"m{m}", 1, (lambda m: lambda x: pb(x & m))(m)) for m in (2, 3, 4, 5, 6, 7)]
a2 = [adaptive_cov(aff_worlds, aff2_tests, b) for b in range(3)]
f2 = [fixed_best(aff_worlds, aff2_tests, b) for b in range(3)]
chk("affine [0,0,8] both arms, both menus",
    aa == [0, 0, 8] and af == [0, 0, 8] and a2 == [0, 0, 8] and f2 == [0, 0, 8], f"{aa}{af}{a2}{f2}")

# ---------- 2. F1 witness: A vs B abstention sets at b=1 ----------
roster = {w for w, _ in flx_worlds}
certA = menu_cert_set(flx_worlds, flx_tests, (0,))
certB = menu_cert_set(flx_worlds, flx_tests, (1,))
absA, absB = roster - certA, roster - certB
expA = {(2, 1), (3, 0), (3, 1), (4, -1), (4, 0), (4, 1), (5, -1), (5, 0), (6, -1)}
expB = {(2, -1), (3, -1), (3, 0), (4, -1), (4, 0), (4, 1), (5, 0), (5, 1), (6, 1)}
chk("F1: C(1)=15 attained by both A (15) and B (15); adaptive C(1)=15",
    len(certA) == len(certB) == 15 and adaptive_cov(flx_worlds, flx_tests, 1) == 15)
chk("F1: abstention sets exactly as audited; |symdiff|=8; (2,1) in absA only",
    absA == expA and absB == expB and len(absA ^ absB) == 8 and (2, 1) in absA and (2, 1) not in absB)

# ---------- 3. F3 witness: 3-world affine sub-roster (hand-checked too) ----------
aff_r = [(0, "0"), (1, "1"), (2, "0")]
tests_r = [("m3", 1, lambda x: pb(x & 3)), ("m2", 1, lambda x: pb(x & 2))]
ra = [adaptive_cov(aff_r, tests_r, b) for b in range(3)]
rf = [fixed_best(aff_r, tests_r, b) for b in range(3)]
chk("F3: restricted roster {000,001,010} -> adaptive=fixed=[0,1,3]; 0<C(1)=1<N=3, opt 2",
    ra == [0, 1, 3] and rf == [0, 1, 3], f"{ra} {rf}")
full = [(x, str(x & 1)) for x in range(8)]
ctrl_a = [adaptive_cov(full, tests_r, b) for b in range(3)]
ctrl_f = [fixed_best(full, tests_r, b) for b in range(3)]
chk("F3 control: same menu, full roster -> [0,0,8] both arms", ctrl_a == [0, 0, 8] and ctrl_f == [0, 0, 8])
# mechanism: after m3, leaf {000} unanimous though span{3} lacks target 1
leaf0 = [(w, t) for w, t in aff_r if pb(w & 3) == 0]
leaf1 = [(w, t) for w, t in aff_r if pb(w & 3) == 1]
chk("F3 mechanism: m3-leaf {000} unanimous, other leaf mixed (span condition broken)",
    len({t for _, t in leaf0}) == 1 and len({t for _, t in leaf1}) == 2)

# ---------- 4. F4: the 4-world witness + exhaustive sweeps ----------
t3 = [(f"t{i}", 1, (lambda i: lambda w: w[i])(i)) for i in range(3)]
w4 = [((0, 0, 0), "0"), ((0, 0, 1), "1"), ((0, 1, 0), "1"), ((1, 0, 0), "0")]
g4, o4 = greedy(w4, t3, 2), adaptive_cov(w4, t3, 2)
chk("F4: 4-world witness {000:0,001:1,010:1,100:0} b=2 -> greedy 2 < optimal 4 (hand-checked)",
    g4 == 2 and o4 == 4, f"greedy={g4} opt={o4}")

readings = list(itertools.product((0, 1), repeat=3))
per_size = {}
b1_wit = 0
n_fixtures_b1 = 0
for nw in range(2, 8):
    cnt = 0
    for combo in itertools.combinations(readings, nw):
        for tmask in range(1, 2 ** nw - 1):
            worlds = [(r, str((tmask >> j) & 1)) for j, r in enumerate(combo)]
            n_fixtures_b1 += 1
            if greedy(worlds, t3, 1) < adaptive_cov(worlds, t3, 1):
                b1_wit += 1
            if nw <= 4:
                if greedy(worlds, t3, 2) < adaptive_cov(worlds, t3, 2):
                    cnt += 1
    if nw <= 4:
        per_size[nw] = cnt
chk("F4 sweep: all-size b=1 scan covers 5,796 fixtures, zero witnesses",
    n_fixtures_b1 == 5796 and b1_wit == 0, f"fixtures={n_fixtures_b1} b1wit={b1_wit}")
chk("F4 sweep sizes 2-4 at b=2: 0, 0, 112 witnesses (min size 4, not 7)",
    per_size == {2: 0, 3: 0, 4: 112}, f"{per_size}")

# ---------- 5. F0: census ----------
src = open("/home/user/public-apis/lab/loop/pocket/coverage.py").read()
lines = src.splitlines()
hits = [i + 1 for i, l in enumerate(lines) if "CG-SELECT" in l]
chk("F0: 'CG-SELECT' appears only at line 25 (docstring); no fixture computes it",
    hits == [25])

print()
print("JUDGE REPRODUCTION: " + ("ALL CLEAN" if OK else "DISCREPANCIES FOUND"))

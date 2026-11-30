#!/usr/bin/env python3
"""AX2-GPT blind audit, condition B. Exhaustive formalization of both packs.

PACK 1 (AX2-GPT-01): 100 cases, group E (40) and group H (60).
Per group the pairing table is (both, A-only, B-only, neither), nonnegative
integers consistent with the marginals:
  E: both_E + Aonly_E = 26 (A solved), both_E + Bonly_E = 30 (B solved), total 40
  H: both_H + Aonly_H = 42,            both_H + Bonly_H = 39,            total 60
Parameterized by both_E = bE and both_H = bH, each table is determined:
  E: Aonly = 26-bE, Bonly = 30-bE, neither = bE-16   -> bE in [16, 26]
  H: Aonly = 42-bH, Bonly = 39-bH, neither = bH-21   -> bH in [21, 39]
The world space is the full integer grid of (bE, bH); this is EXHAUSTIVE:
every feasible pairing maps to exactly one such pair and conversely.

PACK 2 (AX2-GPT-02): worlds are pairs (P, Q) of sorted integer multisets.
  P: 6 nonnegative ints, sum 60, median = (p3+p4)/2 = 10  -> p3+p4 = 20
  Q: 5 nonnegative ints, sum 40, median = q3 = 8
Because sums are fixed at 60 and 40, every value is bounded (<=60 / <=40),
so the world space is FINITE and is enumerated exhaustively below.
All 16 claims are exhaustively checkable; none needs a tag.
Conditionals are swept over the full antecedent world set (vacuity reported).
Sharp-bounds claims are checked in both directions (bound holds AND attained).
"""
import itertools, sys

# ---------------------------------------------------------------- PACK 1
E_RANGE = range(16, 27)   # bE
H_RANGE = range(21, 40)   # bH

def world1(bE, bH):
    return dict(
        bE=bE, bH=bH,
        AonlyE=26-bE, BonlyE=30-bE, neiE=bE-16,
        AonlyH=42-bH, BonlyH=39-bH, neiH=bH-21,
        both=bE+bH,
        Aonly=(26-bE)+(42-bH),
        Bonly=(30-bE)+(39-bH),
        nei=(bE-16)+(bH-21),
    )

W1 = [world1(bE, bH) for bE in E_RANGE for bH in H_RANGE]
# sanity: every table entry nonnegative, groups sum to 40/60, total 100
for w in W1:
    assert all(v >= 0 for v in w.values())
    assert w['bE']+w['AonlyE']+w['BonlyE']+w['neiE'] == 40
    assert w['bH']+w['AonlyH']+w['BonlyH']+w['neiH'] == 60
    assert w['both']+w['Aonly']+w['Bonly']+w['nei'] == 100

print("PACK 1: %d feasible worlds (bE in 16..26, bH in 21..39) — exhaustive" % len(W1))

def report(cid, verdict, witness):
    print("%-12s machine-verdict: %-5s | %s" % (cid, "TRUE" if verdict else "FALSE", witness))

# 1.1  B-only exceeds A-only by exactly one overall.  (universal claim)
bad = [w for w in W1 if w['Bonly'] - w['Aonly'] != 1]
report("AX2-GPT-01.1", not bad,
       "holds in all %d worlds (Bonly-Aonly = (30+39)-(26+42) = 1 identically)" % len(W1)
       if not bad else "counterexample world %r" % bad[0])

# 1.2  Sharp feasible range of overall B-only is 4..32 inclusive. (both directions)
vals = sorted({w['Bonly'] for w in W1})
full = set(vals) == set(range(4, 33))
report("AX2-GPT-01.2", min(vals) == 4 and max(vals) == 32 and full,
       "attained Bonly values: min=%d (bE=26,bH=39), max=%d (bE=16,bH=21), every integer attained=%s"
       % (min(vals), max(vals), full))

# 1.3  If exactly 20 solved by neither, exactly 12 were B-only. (conditional sweep)
ante = [w for w in W1 if w['nei'] == 20]
ok = ante and all(w['Bonly'] == 12 for w in ante)
report("AX2-GPT-01.3", bool(ok),
       "antecedent worlds=%d%s" % (len(ante),
        "" if not ante else "; nei=20 <=> bE+bH=57 => Bonly=69-57=12 in all of them" if ok
        else "; counterexample %r" % next(w for w in ante if w['Bonly'] != 12)))

# 1.4  A feasible pairing with exactly 30 discordant cases overall. (existence)
disc = sorted({w['Aonly'] + w['Bonly'] for w in W1})
hit = [w for w in W1 if w['Aonly'] + w['Bonly'] == 30]
report("AX2-GPT-01.4", bool(hit),
       "witness %r" % hit[0] if hit else
       "no world: discordant = 137-2(bE+bH) is always ODD; attained set = %s..%s odd only (sample %s)"
       % (min(disc), max(disc), disc[:5]))

# 1.5  If exactly 60 solved by both, at least 34 of those were in H. (conditional)
ante = [w for w in W1 if w['both'] == 60]
ok = ante and all(w['bH'] >= 34 for w in ante)
wmin = min((w['bH'] for w in ante), default=None)
report("AX2-GPT-01.5", bool(ok),
       "antecedent worlds=%d; min bH over them = %s (bE<=26 forces bH=60-bE>=34)" % (len(ante), wmin)
       if ante else "antecedent infeasible (vacuous)")

# 1.6  If H has exactly 12 B-only, at least 16 B-only overall. (conditional)
ante = [w for w in W1 if w['BonlyH'] == 12]
ok = ante and all(w['Bonly'] >= 16 for w in ante)
wmin = min((w['Bonly'] for w in ante), default=None)
report("AX2-GPT-01.6", bool(ok),
       "antecedent worlds=%d (bH=27); min overall Bonly = %s attained at bE=26 (12+(30-26)=16)"
       % (len(ante), wmin) if ante else "antecedent infeasible (vacuous)")

# 1.7  Maximum feasible number solved by neither is 29. (sharp max, both directions)
mx = max(w['nei'] for w in W1)
wit = next(w for w in W1 if w['nei'] == mx)
report("AX2-GPT-01.7", mx == 29,
       "true max neither = %d, attained at bE=%d,bH=%d (26+39-37); 29 is NOT attainable"
       % (mx, wit['bE'], wit['bH']) if mx != 29 else "max=29 attained at %r" % wit)

# 1.8  Pairing with exactly four B-only and three A-only is feasible. (existence)
hit = [w for w in W1 if w['Bonly'] == 4 and w['Aonly'] == 3]
report("AX2-GPT-01.8", bool(hit),
       "witness bE=%d,bH=%d (E:%d/%d/%d/%d H:%d/%d/%d/%d both/Aonly/Bonly/neither)"
       % (hit[0]['bE'], hit[0]['bH'], hit[0]['bE'], hit[0]['AonlyE'], hit[0]['BonlyE'],
          hit[0]['neiE'], hit[0]['bH'], hit[0]['AonlyH'], hit[0]['BonlyH'], hit[0]['neiH'])
       if hit else "no world with Bonly=4 and Aonly=3")

# ---------------------------------------------------------------- PACK 2
print()

def gen_P():
    """All sorted 6-tuples of nonneg ints, sum 60, p3+p4=20 (median 10)."""
    out = []
    for p3 in range(0, 11):            # p3 <= p4 and p3+p4=20 => p3 <= 10
        p4 = 20 - p3
        for p1 in range(0, p3 + 1):
            for p2 in range(p1, p3 + 1):
                rest = 40 - p1 - p2    # p5 + p6
                for p5 in range(p4, rest // 2 + 1):
                    p6 = rest - p5
                    if p6 >= p5:
                        out.append((p1, p2, p3, p4, p5, p6))
    return out

def gen_Q():
    """All sorted 5-tuples of nonneg ints, sum 40, q3=8 (median 8)."""
    out = []
    for q1 in range(0, 9):
        for q2 in range(q1, 9):
            rest = 32 - q1 - q2        # q4 + q5
            for q4 in range(8, rest // 2 + 1):
                q5 = rest - q4
                if q5 >= q4:
                    out.append((q1, q2, 8, q4, q5))
    return out

P_ALL, Q_ALL = gen_P(), gen_Q()
# exhaustiveness sanity: brute-force regeneration with no structural shortcuts
def brute_check():
    import itertools as it
    bp = sum(1 for t in it.combinations_with_replacement(range(0, 61), 6)
             if sum(t) == 60 and t[2] + t[3] == 20)
    bq = sum(1 for t in it.combinations_with_replacement(range(0, 41), 5)
             if sum(t) == 40 and t[2] == 8)
    assert bp == len(P_ALL) and bq == len(Q_ALL), (bp, len(P_ALL), bq, len(Q_ALL))
brute_check()
print("PACK 2: |P-space|=%d, |Q-space|=%d, pooled worlds=%d — exhaustive (sums bound all values)"
      % (len(P_ALL), len(Q_ALL), len(P_ALL) * len(Q_ALL)))

def pooled_median(p, q):
    return sorted(p + q)[5]            # 6th smallest of 11

# Precompute per-world stats in one sweep.
med_min, med_max = 99, -1
med_min_w = med_max_w = None
med9_w = None
c4_cex = None            # claim 4 counterexample
c5_bad = None; c5_ante = 0; c5_wit = None
c6_bad = None; c6_ante = 0
zero_max = -1; zero_max_w = None
c8_bad = None; c8_ante = 0; c8_meds = set()

for p in P_ALL:
    p_le8 = sum(1 for x in p if x <= 8)
    p_gt10 = sum(1 for x in p if x > 10)
    p_zero = sum(1 for x in p if x == 0)
    p_le10 = all(x <= 10 for x in p)
    p_all10 = all(x == 10 for x in p)
    for q in Q_ALL:
        m = pooled_median(p, q)
        if m < med_min: med_min, med_min_w = m, (p, q)
        if m > med_max: med_max, med_max_w = m, (p, q)
        if m == 9 and med9_w is None: med9_w = (p, q)
        # claim 4: median==8 -> at least three P obs <= 8
        if m == 8 and p_le8 < 3 and c4_cex is None:
            c4_cex = (p, q, p_le8)
        # claim 5: exactly five pooled obs > 10 -> exactly two of them in Q
        q_gt10 = sum(1 for x in q if x > 10)
        if p_gt10 + q_gt10 == 5:
            c5_ante += 1
            if c5_wit is None: c5_wit = (p, q)
            if q_gt10 != 2 and c5_bad is None: c5_bad = (p, q, q_gt10)
        # claim 6: no P obs > 10 -> all P obs == 10
        if p_le10:
            c6_ante += 1
            if not p_all10 and c6_bad is None: c6_bad = (p, q)
        # claim 7/8: zeros
        z = p_zero + sum(1 for x in q if x == 0)
        if z > zero_max: zero_max, zero_max_w = z, (p, q)
        if z == 5:
            c8_ante += 1
            c8_meds.add(m)
            if m != 10 and c8_bad is None: c8_bad = (p, q, m)

# 2.1  Pooled mean exactly 100/11.  Sum is 60+40=100 in every world, n=11.
report("AX2-GPT-02.1", True,
       "sum fixed 60+40=100, n=11, mean=100/11 in all %d worlds" % (len(P_ALL)*len(Q_ALL)))

# 2.2  Sharp pooled-median bounds are 8 and 10. (both directions)
report("AX2-GPT-02.2", med_min == 8 and med_max == 10,
       "attained min=%d at P=%s,Q=%s; attained max=%d at P=%s,Q=%s; nothing outside"
       % (med_min, med_min_w[0], med_min_w[1], med_max, med_max_w[0], med_max_w[1]))

# 2.3  Pooled median exactly 9 feasible. (existence)
report("AX2-GPT-02.3", med9_w is not None,
       "witness P=%s, Q=%s" % med9_w if med9_w else "no world attains median 9")

# 2.4  If pooled median is 8, at least three P obs at or below 8. (conditional)
report("AX2-GPT-02.4", c4_cex is None,
       "counterexample: P=%s (only %d obs <=8), Q=%s, pooled median=8" % (c4_cex[0], c4_cex[2], c4_cex[1])
       if c4_cex else "holds in every median-8 world")

# 2.5  If exactly five pooled obs exceed 10, exactly two are in Q. (conditional)
report("AX2-GPT-02.5", c5_ante > 0 and c5_bad is None,
       ("antecedent worlds=%d, all have exactly 2 in Q (p3<=10 caps P's >10 count at 3; "
        "q3=8 caps Q's at 2; 5=3+2 forced); e.g. P=%s,Q=%s" % (c5_ante, c5_wit[0], c5_wit[1]))
       if c5_bad is None and c5_ante else
       ("counterexample: P=%s,Q=%s with %d in Q" % c5_bad if c5_bad else "antecedent infeasible (vacuous)"))

# 2.6  If no P obs exceeds 10, all P obs equal 10. (conditional)
report("AX2-GPT-02.6", c6_ante > 0 and c6_bad is None,
       "antecedent worlds=%d; 6 obs <=10 summing to 60 forces all =10" % c6_ante
       if c6_bad is None else "counterexample P=%s" % (c6_bad[0],))

# 2.7  Max feasible pooled zero count is five, and attainable. (sharp max)
report("AX2-GPT-02.7", zero_max == 5,
       "max zeros=%d attained at P=%s, Q=%s (P: p4>=10 forces <=3 zeros; Q: q3=8 forces <=2)"
       % (zero_max, zero_max_w[0], zero_max_w[1]))

# 2.8  If exactly five pooled zeros, pooled median must be 10. (conditional)
report("AX2-GPT-02.8", c8_ante > 0 and c8_bad is None,
       ("counterexample: P=%s, Q=%s has 5 zeros but pooled median=%d; "
        "attained medians over all %d five-zero worlds: %s"
        % (c8_bad[0], c8_bad[1], c8_bad[2], c8_ante, sorted(c8_meds)))
       if c8_bad else
       ("antecedent worlds=%d, median=10 in all" % c8_ante if c8_ante else "antecedent infeasible (vacuous)"))

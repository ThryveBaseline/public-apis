# Pack 2: nonneg integer latencies.
# P: 6 obs, sum 60, sample median (p3+p4)/2 = 10  -> p3+p4 = 20 (sorted, 1-indexed)
# Q: 5 obs, sum 40, sample median q3 = 8
# Pooled: 11 obs, median = 6th smallest.
# Enumerate ALL multisets for P and Q (sorted nondecreasing tuples).

from fractions import Fraction

def gen_P():
    out = []
    # p1<=p2<=p3<=p4<=p5<=p6, p3+p4=20, sum 60
    for p3 in range(0, 11):           # p3 <= p4 => p3 <= 10
        p4 = 20 - p3
        for p1 in range(0, p3 + 1):
            for p2 in range(p1, p3 + 1):
                rest = 60 - p1 - p2 - 20   # p5+p6
                # p4 <= p5 <= p6
                for p5 in range(p4, rest // 2 + 1):
                    p6 = rest - p5
                    if p6 >= p5:
                        out.append((p1, p2, p3, p4, p5, p6))
    return out

def gen_Q():
    out = []
    for q1 in range(0, 9):
        for q2 in range(q1, 9):
            rest = 40 - q1 - q2 - 8       # q4+q5
            for q4 in range(8, rest // 2 + 1):
                q5 = rest - q4
                if q5 >= q4:
                    out.append((q1, q2, 8, q4, q5))
    return out

P = gen_P()
Q = gen_Q()
print("|P| =", len(P), " |Q| =", len(Q), " combos =", len(P) * len(Q))

# sanity
assert all(sum(p) == 60 and p[2] + p[3] == 20 and list(p) == sorted(p) and min(p) >= 0 for p in P)
assert all(sum(q) == 40 and q[2] == 8 and list(q) == sorted(q) and min(q) >= 0 for q in Q)

def pooled_median2(p, q):
    s = sorted(p + q)
    return s[5]  # 6th smallest of 11

# Claim 1: pooled mean exactly 100/11 — sums fixed: (60+40)/11
print("C1 pooled mean:", Fraction(60 + 40, 11), "== 100/11:", Fraction(100, 11) == Fraction(60 + 40, 11))

# Claims 2 & 3: pooled median range and attainability of 9
med_vals = set()
witness = {}
for p in P:
    for q in Q:
        m = pooled_median2(p, q)
        if m not in med_vals:
            med_vals.add(m)
            witness[m] = (p, q)
print("C2/C3 pooled median values:", sorted(med_vals))
for m in sorted(med_vals):
    print("  median", m, "witness P=", witness[m][0], "Q=", witness[m][1])

# Claim 4: pooled median == 8 -> at least three P obs <= 8 ?
min_le8 = None
cex4 = None
for p in P:
    cnt = sum(1 for v in p if v <= 8)
    if cnt >= 3:
        continue  # cannot be a counterexample
    for q in Q:
        if pooled_median2(p, q) == 8:
            if min_le8 is None or cnt < min_le8:
                min_le8 = cnt
                cex4 = (p, q, cnt)
print("C4 counterexample (median 8 with <3 P obs <=8):", cex4)

# Claim 5: exactly five pooled obs > 10 -> exactly two in Q?
viol5 = None
ante5 = 0
qcounts = set()
for p in P:
    cp = sum(1 for v in p if v > 10)
    for q in Q:
        cq = sum(1 for v in q if v > 10)
        if cp + cq == 5:
            ante5 += 1
            qcounts.add(cq)
            if cq != 2 and viol5 is None:
                viol5 = (p, q, cq)
print("C5 antecedent combos:", ante5, "Q-counts seen:", qcounts, "violation:", viol5)

# Claim 6: no P obs > 10 -> all P obs == 10 ?
viol6 = [p for p in P if max(p) <= 10 and p != (10,) * 6]
print("C6 P multisets with max<=10 and not all-10:", viol6[:5], "count:", len(viol6))

# Claim 7: max pooled zero count == 5 and attainable?
maxz = -1
wit7 = None
for p in P:
    zp = sum(1 for v in p if v == 0)
    for q in Q:
        z = zp + sum(1 for v in q if v == 0)
        if z > maxz:
            maxz = z
            wit7 = (p, q)
print("C7 max pooled zeros:", maxz, "witness:", wit7)

# Claim 8: exactly five pooled zeros -> pooled median must be 10 ?
meds8 = set()
wit8 = {}
for p in P:
    zp = sum(1 for v in p if v == 0)
    for q in Q:
        z = zp + sum(1 for v in q if v == 0)
        if z == 5:
            m = pooled_median2(p, q)
            if m not in meds8:
                meds8.add(m)
                wit8[m] = (p, q)
print("C8 medians when exactly five zeros:", sorted(meds8))
for m in sorted(meds8):
    print("  median", m, "witness:", wit8[m])

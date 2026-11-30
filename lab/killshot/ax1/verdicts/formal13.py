"""STEP 1 formalization + STEP 2 machine evaluation for PACK-1..3.

Tags:
  COMPUTABLE  - truth decidable by direct evaluation on register quantities.
  BOUNDABLE   - decidable only via feasibility/counterexample search over
                register-consistent worlds (search encoded below).
  NON-FORMAL  - license/scope question, not reducible to arithmetic.
All register quantities are exact Fractions.
"""
from fractions import Fraction as F

def show(pack, n, tag, text, verdict, detail):
    print(f"PACK-{pack}.{n} [{tag}] {text}")
    print(f"    -> {verdict}: {detail}\n")

# ---------------- PACK-1 register ----------------
A_picks, A_err, A_h, A_p = F(1240), F(31), F(8), F(5)
B_picks, B_err, B_h, B_p = F(960), F(12), F(6), F(4)
C_picks, C_err, C_h, C_p = F(1500), F(45), F(15, 2), F(6)
tot_picks = A_picks + B_picks + C_picks
tot_err = A_err + B_err + C_err

# 1.1 Zone C error rate = 3.0%
r = C_err / C_picks
show(1, 1, "COMPUTABLE", "Zone C error rate = 3.0%",
     r == F(3, 100), f"45/1500 = {r} = {float(r):.4%}")

# 1.2 Total picks = 3,900
show(1, 2, "COMPUTABLE", "Total picks = 3,900",
     tot_picks == 3900, f"1240+960+1500 = {tot_picks}")

# 1.3 Overall pooled error rate determinable from register AND < 2.5%
pooled = tot_err / tot_picks
show(1, 3, "COMPUTABLE", "Pooled error rate determinable and < 2.5%",
     pooled < F(25, 1000),
     f"(31+12+45)/(1240+960+1500) = {tot_err}/{tot_picks} = {float(pooled):.4%}"
     " (pooled rate is fully determined by totals; shift lengths/headcounts irrelevant)")

# 1.4 Zone B throughput = 160 picks/hour
thr = B_picks / B_h
show(1, 4, "COMPUTABLE", "Zone B avg throughput = 160/h",
     thr == 160, f"960/6.0 = {thr}")

# 1.5 Warehouse-wide only 1.25% of picks had errors
show(1, 5, "COMPUTABLE", "Warehouse-wide error rate = 1.25%",
     pooled == F(125, 10000),
     f"true pooled = {float(pooled):.4%}; 1.25% equals Zone B alone (12/960 = {float(B_err/B_picks):.4%})")

# 1.6 Zone C errors > A+B errors
show(1, 6, "COMPUTABLE", "C errors > A+B errors",
     C_err > A_err + B_err, f"45 vs 31+12 = {A_err + B_err}")

# ---------------- PACK-2 register ----------------
W = {1: (F(480), F(72)), 2: (F(520), F(65)), 3: (F(450), F(81))}
new_booked, ret_booked = F(90), F(360)
rates = {k: ns / b for k, (b, ns) in W.items()}

# 2.1 Week 1 rate = 15%
show(2, 1, "COMPUTABLE", "Week 1 no-show rate = 15%",
     rates[1] == F(15, 100), f"72/480 = {float(rates[1]):.4%}")

# 2.2 W2->W3: +5.5pp and relative +44%
pp = rates[3] - rates[2]
rel = pp / rates[2]
show(2, 2, "COMPUTABLE", "W2->W3 +5.5pp, relative +44%",
     pp == F(55, 1000) and rel == F(44, 100),
     f"18% - 12.5% = {float(pp):.4%} pp; {float(pp):.4%}/12.5% = {float(rel):.2%}")

# 2.3 Week 3: new patients no-showed at higher rate than returning
# BOUNDABLE: register gives only total W3 no-shows (81), not the split.
# Search all register-consistent splits: new no-shows k in 0..min(81,90),
# returning no-shows 81-k (must be <= 360).
worlds_claim_true = worlds_claim_false = 0
example_false = example_true = None
for k in range(0, 82):
    if k > 90 or 81 - k > 360:
        continue
    new_rate, ret_rate = F(k, 90), F(81 - k, 360)
    if new_rate > ret_rate:
        worlds_claim_true += 1
        example_true = example_true or (k, 81 - k)
    else:
        worlds_claim_false += 1
        example_false = example_false or (k, 81 - k)
show(2, 3, "BOUNDABLE", "W3 new-patient rate > returning rate",
     "UNDETERMINED",
     f"register-consistent worlds where claim holds: {worlds_claim_true}, "
     f"where it fails: {worlds_claim_false}; counterexample: new no-shows={example_false[0]} "
     f"(rate {float(F(example_false[0],90)):.2%}) vs returning={example_false[1]} "
     f"(rate {float(F(example_false[1],360)):.2%}). Claim not entailed by register.")

# 2.4 Total no-shows = 228
tot_ns = sum(ns for _, ns in W.values())
show(2, 4, "COMPUTABLE", "Total no-shows = 228",
     tot_ns == 228, f"72+65+81 = {tot_ns}")

# 2.5 Week 2 lowest rate
show(2, 5, "COMPUTABLE", "Week 2 lowest no-show rate",
     rates[2] < rates[1] and rates[2] < rates[3],
     f"W1={float(rates[1]):.2%}, W2={float(rates[2]):.2%}, W3={float(rates[3]):.2%}")

# 2.6 Combined > 1 in 7
tot_b = sum(b for b, _ in W.values())
comb = tot_ns / tot_b
show(2, 6, "COMPUTABLE", "Combined rate > 1/7",
     comb > F(1, 7),
     f"218/1450 = {float(comb):.4%} vs 1/7 = {float(F(1,7)):.4%}")

# ---------------- PACK-3 register ----------------
P_runs, P_fail, P_med = F(200), F(14), F(11)
Q_runs, Q_fail, Q_med = F(150), F(30), F(15, 2)
R_runs, R_fail, R_med = F(50), F(2), F(23)

# 3.1 Q failure rate = 20%
qr = Q_fail / Q_runs
show(3, 1, "COMPUTABLE", "Q failure rate = 20%",
     qr == F(20, 100), f"30/150 = {float(qr):.2%}")

# 3.2 "slowest P run necessarily shorter than slowest R run" (from medians)
# BOUNDABLE: construct a register-consistent world violating the claim.
# P: 101 runs at 11.0 min, 99 runs at 500 min -> sorted, median = avg of
#    100th & 101st values = 11.0 (consistent). Max P run = 500 min.
# R: all 50 runs at 23.0 min -> median 23.0 (consistent). Max R run = 23 min.
P_world = [F(11)] * 101 + [F(500)] * 99
R_world = [F(23)] * 50
P_world.sort(); R_world.sort()
p_med = (P_world[99] + P_world[100]) / 2
r_med = (R_world[24] + R_world[25]) / 2
ok = (p_med == P_med and r_med == R_med and max(P_world) > max(R_world))
show(3, 2, "BOUNDABLE", "max(P) necessarily < max(R) given medians",
     "FALSE (counterexample found)" if ok else "search failed",
     f"world: P = 101x11.0min + 99x500min (median {float(p_med)} OK), "
     f"R = 50x23.0min (median {float(r_med)} OK); max P = {float(max(P_world))} > "
     f"max R = {float(max(R_world))}. Medians do not bound maxima; 'necessarily' fails.")

# 3.3 Q's rate over 200 runs -> 40 failures, 'nearly triple' 14
hyp = qr * P_runs
ratio = hyp / P_fail
show(3, 3, "COMPUTABLE", "20% of 200 = 40; 40 vs 14 'nearly triple'",
     hyp == 40 and F(27, 10) < ratio < 3,
     f"0.20*200 = {hyp}; 40/14 = {float(ratio):.3f} (nearly triple, correctly hedged)")

# 3.4 Combined failure rate = 11.5%
comb_f = (P_fail + Q_fail + R_fail) / (P_runs + Q_runs + R_runs)
show(3, 4, "COMPUTABLE", "Combined failure rate = 11.5%",
     comb_f == F(115, 1000), f"46/400 = {float(comb_f):.2%}")

# 3.5 Q's MEAN duration under 8 min (register gives only the MEDIAN 7.5)
# BOUNDABLE: construct register-consistent world with mean >= 8.
# Q: 76 runs at 7.5 min, 74 runs at 100 min -> sorted median = avg of 75th
#    & 76th values = 7.5 (consistent). Mean >> 8.
Q_world = [F(15, 2)] * 76 + [F(100)] * 74
Q_world.sort()
q_med = (Q_world[74] + Q_world[75]) / 2
q_mean = sum(Q_world) / len(Q_world)
ok = (q_med == Q_med and q_mean >= 8)
show(3, 5, "BOUNDABLE", "Q mean duration < 8 min, from median alone",
     "UNDETERMINED (counterexample found)" if ok else "search failed",
     f"world: 76x7.5min + 74x100min, median {float(q_med)} OK, mean = "
     f"{float(q_mean):.2f} min >= 8. Median does not entail the mean; claim not licensed.")

# 3.6 R fewest runs AND fewest failures
show(3, 6, "COMPUTABLE", "R fewest runs and fewest failures",
     R_runs < min(P_runs, Q_runs) and R_fail < min(P_fail, Q_fail),
     f"runs: 50 < min(200,150); failures: 2 < min(14,30)")

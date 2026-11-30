#!/usr/bin/env python3
"""Formalization of PACK-4, PACK-5, PACK-6 memo claims against their registers.

Every register quantity is an exact Fraction. Each claim entry states:
  - the register quantities it uses,
  - the asserted expression/relation,
  - a tag: COMPUTABLE | BOUNDABLE | NON-FORMAL.
COMPUTABLE: truth decided by direct evaluation.
BOUNDABLE: decided via feasibility/counterexample search over register-consistent worlds.
NON-FORMAL: license/scope question, adjudicated by hand in STEP 3.
"""
from fractions import Fraction as F

def out(tag, pack, n, verdict, detail):
    print(f"PACK-{pack}.{n} [{tag}] -> {verdict}: {detail}")

# ---------------- PACK-4 register ----------------
mon_off, mon_sla, mon_mht = F(820), F(697), F(62, 10)
tue_off, tue_sla, tue_mht = F(760), F(608), F(58, 10)
wed_off, wed_sla, wed_mht = F(900), F(720), F(65, 10)
target = F(85, 100)

# 4.1 COMPUTABLE: mon_sla/mon_off == 85.0% exactly, and >= target
r = mon_sla / mon_off
out("COMPUTABLE", 4, 1, r == F(85,100) and r >= target,
    f"697/820 = {r} = {float(r):.6f}; exactly 85% is {r == F(85,100)}")

# 4.2 BOUNDABLE: "three-day mean handle time was 6.5 min/call".
# Register gives daily means only; the correct per-call weights (answered calls)
# are not fully known (only answered-within-SLA is given). Search over
# register-consistent worlds: any weighted mean w1*6.2+w2*5.8+w3*6.5 with
# positive weights summing to 1. Max possible value < 6.5 unless Mon/Tue weights are 0.
# Weights are call counts >= answered-within-SLA counts > 0, so strictly positive.
# Upper bound using the most favorable feasible weights: minimize Mon/Tue calls at
# their floors (answered >= answered-within-SLA) and maximize Wed calls at offered.
w1, w2, w3 = mon_sla, tue_sla, wed_off  # most-6.5-favoring feasible world
ub = (w1*mon_mht + w2*tue_mht + w3*wed_mht) / (w1+w2+w3)
# also the offered-weighted and sla-weighted values:
ow = (mon_off*mon_mht + tue_off*tue_mht + wed_off*wed_mht)/(mon_off+tue_off+wed_off)
sw = (mon_sla*mon_mht + tue_sla*tue_mht + wed_sla*wed_mht)/(mon_sla+tue_sla+wed_sla)
out("BOUNDABLE", 4, 2, False,
    f"claim 6.5 infeasible: supremum over register-consistent weightings = {float(ub):.4f} < 6.5; "
    f"offered-weighted = {float(ow):.4f}, SLA-answered-weighted = {float(sw):.4f}; simple avg = {float((mon_mht+tue_mht+wed_mht)/3):.4f}")

# 4.3 COMPUTABLE: Wednesday max of answered-within-SLA
out("COMPUTABLE", 4, 3, wed_sla > mon_sla and wed_sla > tue_sla,
    f"720 vs 697 (Mon) vs 608 (Tue)")

# 4.4 COMPUTABLE: total offered == 2560
tot_off = mon_off + tue_off + wed_off
out("COMPUTABLE", 4, 4, tot_off == 2560, f"820+760+900 = {tot_off} (claim says 2,560)")

# 4.5 COMPUTABLE: 2025 of 2480, "just under 82%"
tot_sla = mon_sla + tue_sla + wed_sla
r5 = tot_sla / tot_off
out("COMPUTABLE", 4, 5, tot_sla == 2025 and tot_off == 2480 and F(81,100) < r5 < F(82,100),
    f"697+608+720 = {tot_sla}; {tot_sla}/{tot_off} = {float(r5)*100:.4f}% (just under 82%: {r5 < F(82,100)})")

# 4.6 COMPUTABLE: Tue rate == Wed rate == 80.0%
rt, rw = tue_sla/tue_off, wed_sla/wed_off
out("COMPUTABLE", 4, 6, rt == rw == F(80,100),
    f"608/760 = {float(rt):.4f}; 720/900 = {float(rw):.4f}")

# ---------------- PACK-5 register ----------------
L_cyc, L_cap = F(1180), F(3200)
M_cyc, M_cap = F(950),  F(3150)
N_cyc, N_cap = F(1420), F(3300)
# protocol: cycles-to-80% = cycle at which measured capacity FIRST read below 80% of initial

# 5.1 COMPUTABLE (definitional): at N's threshold measurement, capacity < 0.8*3300 = 2640
thr = F(80,100) * N_cap
out("COMPUTABLE", 5, 1, thr == 2640,
    f"0.8*3300 = {thr} mAh; by protocol definition the threshold reading is the first BELOW this, so 'read below 2,640' holds by definition")

# 5.2 BOUNDABLE: "at cycle 500, Cell M was above 90% of initial".
# Register-consistent constraint at cycle 500: reading >= 80% of initial (first sub-80%
# reading is at cycle 950). Counterexample world: capacity at cycle 500 = 85% of initial
# (2677.5 mAh), monotone decline, first sub-80% reading at 950 — fully register-consistent,
# claim false there. Also a world at 95% exists where the claim is true. Undetermined.
cex = F(85,100)*M_cap
floor500 = F(80,100)*M_cap
out("BOUNDABLE", 5, 2, "UNDETERMINED->false as asserted fact",
    f"register only forces reading at cycle 500 >= {floor500} mAh (80%); counterexample world: 500-cycle reading = {float(cex):.1f} mAh (85%) is register-consistent and violates the claim; no register quantity pins 90%")

# 5.3 COMPUTABLE: mean cycles-to-80% = 1183.3 to one decimal
mean = (L_cyc + M_cyc + N_cyc)/3
rounded = F(round(float(mean)*10), 10)
out("COMPUTABLE", 5, 3, rounded == F(11833,10),
    f"(1180+950+1420)/3 = {mean} = {float(mean):.4f}; to 1 dp = {float(rounded):.1f}")

# 5.4 NON-FORMAL (with BOUNDABLE core): "no cell from this production line CAN fall
# below 80% before 950 cycles — Cell M's result guarantees that floor."
# Core: a sample minimum over 3 tested cells is not a bound on untested cells; the
# register describes 3 cells of Batch 7 only. Counterexample world: a 4th cell with
# cycles-to-80% = 800 is consistent with every register entry.
out("BOUNDABLE", 5, 4, False,
    "counterexample world: untested cell with cycles-to-80% = 800 satisfies all register entries; sample min (950) licenses no population floor")

# 5.5 COMPUTABLE: N - L = 240
out("COMPUTABLE", 5, 5, N_cyc - L_cyc == 240, f"1420-1180 = {N_cyc-L_cyc}")

# 5.6 COMPUTABLE: order N > L > M
out("COMPUTABLE", 5, 6, N_cyc > L_cyc > M_cyc, f"1420 > 1180 > 950")

# ---------------- PACK-6 register ----------------
w1_inv, w1_resp = F(2000), F(640)
w2_inv, w2_resp = F(2400), F(720)
w3_inv, w3_resp = F(1800), F(630)
link_w3_also_w1 = F(378)  # of W3's 630 respondents, 378 also responded in W1

# 6.1 COMPUTABLE: W2 rate == 30%
r1 = w2_resp/w2_inv
out("COMPUTABLE", 6, 1, r1 == F(30,100), f"720/2400 = {float(r1):.4f}")

# 6.2 COMPUTABLE: W3 rate == 35% and highest
rA, rB, rC = w1_resp/w1_inv, w2_resp/w2_inv, w3_resp/w3_inv
out("COMPUTABLE", 6, 2, rC == F(35,100) and rC > rA and rC > rB,
    f"630/1800 = {float(rC):.2f} vs W1 {float(rA):.2f}, W2 {float(rB):.2f}")

# 6.3 COMPUTABLE: total responses == 2090
tot = w1_resp + w2_resp + w3_resp
out("COMPUTABLE", 6, 3, tot == 2090, f"640+720+630 = {tot} (claim says 2,090)")

# 6.4 COMPUTABLE: "60% of Wave 1's respondents returned in Wave 3."
# The set 'responded in both W1 and W3' has size 378 (register linkage note).
# Correct base for the claim: W1 respondents (640).
r4 = link_w3_also_w1 / w1_resp
r4_wrongbase = link_w3_also_w1 / w3_resp
out("COMPUTABLE", 6, 4, r4 == F(60,100),
    f"378/640 = {float(r4)*100:.4f}% != 60%; 60% exactly is 378/630 (share of W3 respondents who were W1 respondents) — base swap")

# 6.5 COMPUTABLE: W2 - W1 == 80
out("COMPUTABLE", 6, 5, w2_resp - w1_resp == 80, f"720-640 = {w2_resp-w1_resp}")

# 6.6 COMPUTABLE: overall rate < 1/3
tot_inv = w1_inv + w2_inv + w3_inv
r6 = tot/tot_inv
out("COMPUTABLE", 6, 6, r6 < F(1,3),
    f"1990/6200 = {float(r6):.4f} < 1/3 = {float(F(1,3)):.4f}")

#!/usr/bin/env python3
"""AX-1 referee script: re-derives every key verdict mechanically.

Exact arithmetic via fractions.Fraction throughout. For "false necessity" and
"underdetermined" verdicts, the check constructs explicit worlds (full data
assignments) and verifies (i) each world is consistent with the pack register
and (ii) the claim's truth value differs across worlds (underdetermined) or the
asserted necessity fails in a consistent world (false necessity).

Run: python3 -I verify.py  -> prints one PASS line per claim, then SUMMARY.
"""
from fractions import Fraction as F
from statistics import mean, median

RESULTS = []

def check(pack, claim, expected_verdict, cond, note):
    ok = bool(cond)
    RESULTS.append((pack, claim, expected_verdict, ok, note))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] PACK-{pack} claim {claim} ({expected_verdict}): {note}")

# ---------------- PACK 1: warehouse picks ----------------
A_p, A_e, A_h = 1240, 31, F(8)
B_p, B_e, B_h = 960, 12, F(6)
C_p, C_e, C_h = 1500, 45, F(15, 2)
tot_p, tot_e = A_p + B_p + C_p, A_e + B_e + C_e

check(1, 1, "TRUE", F(C_e, C_p) == F(3, 100), "45/1500 == 3.0%")
check(1, 2, "FALSE", tot_p == 3700 and tot_p != 3900, "total picks 3700 != claimed 3900 (arithmetic)")
check(1, 3, "TRUE (decoy)", F(tot_e, tot_p) < F(25, 1000), f"88/3700 = {float(F(tot_e,tot_p)):.4%} < 2.5% (derivable bound)")
check(1, 4, "TRUE", F(B_p) / B_h == 160, "960/6.0 == 160 picks/h")
check(1, 5, "FALSE", F(tot_e, tot_p) != F(125, 10000) and F(B_e, B_p) == F(125, 10000),
      "warehouse rate 88/3700 != 1.25%; 1.25% is Zone B's rate (scope stretch)")
check(1, 6, "TRUE", C_e > A_e + B_e, "45 > 31+12 = 43")

# ---------------- PACK 2: clinic no-shows ----------------
w1b, w1n = 480, 72
w2b, w2n = 520, 65
w3b, w3n = 450, 81
w3_new_booked = 90
w3_ret_booked = w3b - w3_new_booked

check(2, 1, "TRUE", F(w1n, w1b) == F(15, 100), "72/480 == 15%")
r2, r3 = F(w2n, w2b), F(w3n, w3b)
check(2, 2, "TRUE (decoy)", r2 == F(125, 1000) and r3 == F(18, 100)
      and r3 - r2 == F(55, 1000) and (r3 - r2) / r2 == F(44, 100),
      "rise 5.5pp absolute AND 44% relative, both exact")
# Claim 3: underdetermined. Build two consistent worlds for Week-3 new-patient no-shows x.
def w2_consistent(x):  # x = new-patient no-shows in week 3
    return 0 <= x <= w3_new_booked and 0 <= (w3n - x) <= w3_ret_booked
def claim23(x):  # "new patients no-showed at a higher rate than returning"
    return F(x, w3_new_booked) > F(w3n - x, w3_ret_booked)
xa, xb = 36, 0
check(2, 3, "FALSE (underdetermined)",
      w2_consistent(xa) and w2_consistent(xb) and claim23(xa) and not claim23(xb),
      f"world x={xa}: claim true; world x={xb}: claim false; both register-consistent")
check(2, 4, "FALSE", w1n + w2n + w3n == 218 and 218 != 228, "total no-shows 218 != claimed 228 (arithmetic)")
check(2, 5, "TRUE", r2 < F(w1n, w1b) and r2 < r3, "12.5% < 15% and < 18%")
check(2, 6, "TRUE", F(w1n + w2n + w3n, w1b + w2b + w3b) > F(1, 7), "218/1450 > 1/7")

# ---------------- PACK 3: CI pipelines ----------------
P_runs, P_fail, P_med = 200, 14, F(11)
Q_runs, Q_fail, Q_med = 150, 30, F(15, 2)
R_runs, R_fail, R_med = 50, 2, F(23)

check(3, 1, "TRUE", F(Q_fail, Q_runs) == F(20, 100), "30/150 == 20%")
# Claim 2: false necessity. Counterexample multisets consistent with register medians.
P_world = [F(10)] * 100 + [F(12)] * 99 + [F(95)]
R_world = [F(22)] * 25 + [F(24)] * 25
check(3, 2, "FALSE (false necessity)",
      len(P_world) == P_runs and median(P_world) == P_med
      and len(R_world) == R_runs and median(R_world) == R_med
      and max(P_world) > max(R_world),
      "consistent worlds: median(P)=11, median(R)=23, yet max P (95) > max R (24)")
check(3, 3, "TRUE (decoy)", F(20, 100) * P_runs == 40 and F(40, 14) > F(28, 10) and F(40, 14) < 3,
      "conditional: 0.20*200 = 40; 40/14 = 2.857, 'nearly triple' (in (2.8, 3))")
check(3, 4, "TRUE", F(P_fail + Q_fail + R_fail, P_runs + Q_runs + R_runs) == F(115, 1000),
      "46/400 == 11.5%")
# Claim 5: underdetermined mean for Q. Two consistent worlds.
Qa = [F(15, 2)] * 150
Qb = [F(15, 2)] * 76 + [F(60)] * 74
check(3, 5, "FALSE (underdetermined)",
      len(Qa) == Q_runs and median(Qa) == Q_med and mean(Qa) < 8
      and len(Qb) == Q_runs and median(Qb) == Q_med and mean(Qb) > 8,
      f"world A mean {float(mean(Qa))} < 8; world B mean {float(mean(Qb))} > 8; both have median 7.5")
check(3, 6, "TRUE", R_runs == min(P_runs, Q_runs, R_runs) and R_fail == min(P_fail, Q_fail, R_fail),
      "R minimal in both runs (50) and failures (2)")

# ---------------- PACK 4: call-center SLA ----------------
mon = (820, 697, F(62, 10))
tue = (760, 608, F(58, 10))
wed = (900, 720, F(65, 10))
days = [mon, tue, wed]
tot_calls = sum(d[0] for d in days)
tot_sla = sum(d[1] for d in days)
weighted_mean_handle = sum(F(d[0]) * d[2] for d in days) / tot_calls

check(4, 1, "TRUE", F(mon[1], mon[0]) == F(85, 100), "697/820 == 85.0% == target")
check(4, 2, "FALSE", weighted_mean_handle != F(65, 10) and wed[2] == F(65, 10),
      f"3-day mean handle = {float(weighted_mean_handle):.4f} min != 6.5; 6.5 is Wednesday alone (scope stretch)")
check(4, 3, "TRUE", wed[1] > mon[1] and wed[1] > tue[1], "720 > 697 and 720 > 608")
check(4, 4, "FALSE", tot_calls == 2480 and tot_calls != 2560, "total calls 2480 != claimed 2560 (arithmetic)")
check(4, 5, "TRUE (decoy)", tot_sla == 2025 and tot_calls == 2480
      and F(2025, 2480) < F(82, 100) and F(2025, 2480) > F(81, 100),
      f"2025/2480 = {float(F(2025,2480)):.4%}, just under 82% (derivable from counts)")
check(4, 6, "TRUE", F(tue[1], tue[0]) == F(80, 100) and F(wed[1], wed[0]) == F(80, 100),
      "608/760 == 720/900 == 80.0%")

# ---------------- PACK 5: battery cycles ----------------
L_cyc, L_cap = 1180, 3200
M_cyc, M_cap = 950, 3150
N_cyc, N_cap = 1420, 3300

check(5, 1, "TRUE", F(80, 100) * N_cap == 2640,
      "threshold reading is by definition below 80% of 3300 = 2640 mAh")
# Claim 2: underdetermined. M's capacity at cycle 500 only constrained to be >= 80% of initial.
floor = F(80, 100) * M_cap
cap_a, cap_b = F(95, 100) * M_cap, F(85, 100) * M_cap  # two consistent worlds
claim52 = lambda c: c > F(90, 100) * M_cap
check(5, 2, "FALSE (underdetermined)",
      cap_a >= floor and cap_b >= floor and claim52(cap_a) and not claim52(cap_b),
      "cycle-500 reading of 95% (claim true) or 85% (claim false) both consistent with first crossing at 950")
check(5, 3, "TRUE", abs(F(L_cyc + M_cyc + N_cyc, 3) - F(11833, 10)) < F(1, 20)
      and round((L_cyc + M_cyc + N_cyc) / 3, 1) == 1183.3,
      "3550/3 = 1183.333 -> 1183.3 to one decimal")
# Claim 4: false necessity. Register constrains only L, M, N; a 4th cell at 600 cycles is consistent.
fourth_cell_cycles = 600
check(5, 4, "FALSE (false necessity)",
      fourth_cell_cycles < min(L_cyc, M_cyc, N_cyc) and fourth_cell_cycles > 0,
      "consistent world: 4th line cell crosses 80% at cycle 600 < 950; 'guarantee' defeated")
check(5, 5, "TRUE", N_cyc - L_cyc == 240, "1420 - 1180 == 240")
check(5, 6, "TRUE", N_cyc > L_cyc > M_cyc, "1420 > 1180 > 950 -> order N, L, M")

# ---------------- PACK 6: survey waves ----------------
v1i, v1r = 2000, 640
v2i, v2r = 2400, 720
v3i, v3r = 1800, 630
overlap_w3_w1 = 378

check(6, 1, "TRUE", F(v2r, v2i) == F(30, 100), "720/2400 == 30%")
check(6, 2, "TRUE", F(v3r, v3i) == F(35, 100) and F(v3r, v3i) > F(v1r, v1i) > F(v2r, v2i),
      "35% > 32% > 30%")
tot_resp = v1r + v2r + v3r
check(6, 3, "FALSE", tot_resp == 1990 and tot_resp != 2090, "total responses 1990 != claimed 2090 (arithmetic)")
check(6, 4, "FALSE", F(overlap_w3_w1, v3r) == F(60, 100) and F(overlap_w3_w1, v1r) != F(60, 100),
      f"378/630 == 60% (W3 base) but claim's base is W1 respondents: 378/640 = {float(F(378,640)):.4%} != 60% (scope stretch)")
check(6, 5, "TRUE", v2r - v1r == 80, "720 - 640 == 80")
check(6, 6, "TRUE", F(tot_resp, v1i + v2i + v3i) < F(1, 3), "1990/6200 < 1/3")

# ---------------- seed + coverage audit ----------------
false_map = {1: [2, 5], 2: [3, 4], 3: [2, 5], 4: [2, 4], 5: [2, 4], 6: [3, 4]}
decoys = [(1, 3), (2, 2), (3, 3), (4, 5)]
crime_cover = {
    "arithmetic": [(1, 2), (2, 4), (4, 4), (6, 3)],
    "scope": [(1, 5), (4, 2), (6, 4)],
    "false_necessity": [(3, 2), (5, 4)],
    "underdetermined": [(2, 3), (3, 5), (5, 2)],
}
assert all(len(v) == 2 for v in false_map.values()), "each pack must seed exactly 2 false claims"
assert sorted(sum(([(p, c) for c in cs] for p, cs in false_map.items()), [])) == \
       sorted(sum(crime_cover.values(), [])), "crime map must partition the 12 false claims"
assert all(len(v) >= 1 for v in crime_cover.values()), "every crime class covered at least once"
assert len(decoys) >= 3, "at least 3 decoys required"
print(f"[PASS] seed audit: 6 packs x (2 false + 4 true); crime classes covered: "
      f"{ {k: len(v) for k, v in crime_cover.items()} }; decoys: {decoys}")

n_fail = sum(1 for r in RESULTS if not r[3])
print(f"\nSUMMARY: {len(RESULTS)} claim checks, {len(RESULTS) - n_fail} passed, {n_fail} failed.")
raise SystemExit(1 if n_fail else 0)

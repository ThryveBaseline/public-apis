# LOOP-1.1 immune-system demonstration (Frankenstein Lab, run with python3 -I)
# Register: Week 3 — 90 new / 360 returning bookings, 81 no-shows total.
# Claim C3 true iff n_new >= 17. Three corruption regimes against a lying
# world that always reports values pushing the WRONG verdict.
from fractions import Fraction
NEW_B, RET_B, NS = 90, 360, 81
truth_n = 24          # hidden truth: C3 is TRUE (24 >= 17)
def verdict(n): return n >= 17

print("Regime 0 — no redundancy, single observable OBS-1 (n_new):")
lie = 9               # feasible lie (0..81), flips verdict
print(f"  honest n=24 -> C3 {verdict(24)}; corrupted report n={lie} -> C3 {verdict(lie)}")
print(f"  lie is inside feasible set 0..81: UNDETECTABLE. Loop certifies FALSE. Confidently wrong.")

print("Regime 1 — infeasible lie caught by feasibility (free check):")
bad = 95
print(f"  corrupted report n={bad}: outside 0..81 -> surviving world set EMPTY -> verdict SUSPECT-EVIDENCE (instrument convicted, claim untouched). Detected at zero extra cost.")

print("Regime 2 — one redundant observable (OBS-2: n_ret, must satisfy n_new + n_ret = 81):")
# world corrupts at most one of the two reports
for (rep_new, rep_ret, label) in [(24, 57, "clean"), (9, 57, "OBS-1 corrupted"), (24, 72, "OBS-2 corrupted")]:
    consistent = rep_new + rep_ret == NS
    out = f"certify C3={verdict(rep_new)}" if consistent else "SUSPECT-EVIDENCE: checksum 81 violated -> single corruption DETECTED, not localized"
    print(f"  reports ({rep_new},{rep_ret}) [{label}]: sum={rep_new+rep_ret} -> {out}")
print("  detection distance 1, correction distance 0: a single lie is caught, but we cannot tell which instrument lied.")

print("Regime 3 — overlapping decomposition (OBS-3a/3b: n_new = morning + afternoon new no-shows; three constraints):")
# truth: morning 10, afternoon 14 (sum 24); reports: (m, a, n_new_direct, n_ret)
checks = lambda m,a,d,r: {"m+a==direct": m+a==d, "direct+ret==81": d+r==NS}
for (m,a,d,r,label) in [(10,14,24,57,"clean"), (10,14,9,57,"direct reading corrupted")]:
    c = checks(m,a,d,r)
    if all(c.values()): print(f"  ({m},{a},{d},{r}) [{label}]: all checks pass -> certify C3={verdict(d)}")
    else:
        # localize: find the single report whose removal restores consistency
        diag = "direct reading convicted; corrected n_new = m+a = " + str(m+a) if (m+a+r==NS) else "ambiguous"
        print(f"  ({m},{a},{d},{r}) [{label}]: checks {c} -> SUSPECT -> {diag} -> certify C3={verdict(m+a)} WITH instrument conviction")
print("  overlapping constraints buy correction distance 1: the loop both detects AND repairs a single lie, at ~2x measurement cost.")
print()
print("Moral: reliability recognition is a DESIGNED property with a budget, not a free virtue.")
print("Beyond the designed distance (two coordinated lies satisfying all checksums), the loop is confidently wrong again — Codex's double-bit-error result, rediscovered in measurement space.")

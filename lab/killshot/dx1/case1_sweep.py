# CASE 1 — PACK-2 claim 3: Week 3 new vs returning no-show rates.
# Register: 450 booked, 81 no-shows, 90 new-patient bookings, 360 returning.
# Unknown: n = number of Week-3 no-shows that were new-patient bookings.
# Feasible set: n must satisfy 0 <= n <= 90 (bookings) and 0 <= n <= 81 (total
# no-shows) and 81 - n <= 360 (returning no-shows fit in returning bookings).
from fractions import Fraction

NEW_BOOK, RET_BOOK, TOTAL_BOOK, TOTAL_NS = 90, 360, 450, 81
assert NEW_BOOK + RET_BOOK == TOTAL_BOOK

# --- Step 1: re-verify the inherited witness pair (KEY-2) ---
def rates(n):
    return Fraction(n, NEW_BOOK), Fraction(TOTAL_NS - n, RET_BOOK)

def feasible(n):
    return 0 <= n <= NEW_BOOK and 0 <= TOTAL_NS - n <= RET_BOOK

def claim(n):  # claim 3: new rate strictly higher than returning rate
    new, ret = rates(n)
    return new > ret

# World A: n = 36
nA, rA = rates(36)
assert feasible(36)
assert 36 + (TOTAL_NS - 36) == TOTAL_NS            # no-shows total 81
assert nA == Fraction(2, 5) and float(nA) == 0.40  # 36/90 = 40%
assert rA == Fraction(45, 360) == Fraction(1, 8) and float(rA) == 0.125
assert claim(36) is True
# World B: n = 0
nB, rB = rates(0)
assert feasible(0)
assert 0 + (TOTAL_NS - 0) == TOTAL_NS
assert nB == 0 and rB == Fraction(81, 360) == Fraction(9, 40)
assert float(rB) == 0.225
assert claim(0) is False
print("witness pair re-verified: A(n=36): 40.0% > 12.5% -> TRUE; "
      "B(n=0): 0.0% < 22.5% -> FALSE; both sum no-shows to 81")

# --- Threshold derivation check: n/90 > (81-n)/360  <=>  450n > 7290  <=>  n > 16.2 ---
for n in range(0, 200):
    lhs = Fraction(n, 90) > Fraction(81 - n, 360)
    rhs = 450 * n > 7290
    assert lhs == rhs
assert Fraction(7290, 450) == Fraction(81, 5)  # 16.2
assert 7290 % 450 != 0 or Fraction(7290,450).denominator == 1
# exact tie impossible: 450n = 7290 has no integer solution
assert all(450 * n != 7290 for n in range(0, 82))
print("threshold check: claim TRUE iff 450n > 7290 iff n >= 17; "
      "no integer tie (7290/450 = 16.2)")

# --- Step 6: exhaustive sweep over the FULL feasible set ---
feas = [n for n in range(0, 500) if feasible(n)]
assert feas == list(range(0, 82)), feas  # n in {0..81}: 82 worlds
split_values = []
for measured in feas:
    # after measuring n = measured, surviving register-consistent worlds are
    # exactly those with that n; claim truth is a function of n alone
    survivors = [w for w in feas if w == measured]
    verdicts = {claim(w) for w in survivors}
    if len(verdicts) != 1:
        split_values.append(measured)
    # and the verdict matches the threshold rule
    assert (claim(measured)) == (measured >= 17)
assert not split_values
print(f"sweep over full feasible set n in 0..81 ({len(feas)} worlds): "
      "every measured value leaves a unanimous surviving set; no value splits it")
print("verdict map: n in 0..16 -> claim FALSE; n in 17..81 -> claim TRUE")
print("CASE 1 MECHANICAL VERIFICATION: PASS")

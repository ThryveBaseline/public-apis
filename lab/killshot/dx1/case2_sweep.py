# CASE 2 — PACK-5 claim 2: "At cycle 500, Cell M's capacity was above 90% of
# its initial capacity." Register: M initial 3,150 mAh; 950 cycles to 80%;
# capacity measured after every 10th cycle; "cycles to 80%" = cycle count at
# which measured capacity FIRST read below 80% of initial.
#
# World model: a register-consistent world for Cell M is a sequence of logged
# capacity readings C(10), C(20), ..., C(950), ... with
#   (R1) C(10k) >= 2520.0 mAh (80% of 3150) for all 10k <= 940, and
#   (R2) C(950) < 2520.0 mAh  (first crossing at 950).
# Physical sanity used only to BOUND the sweep, not to shrink the set:
# readings lie in [0, CAP_HI]; CAP_HI = 110% of initial (3465) is generous.
# The space is infinite (a continuum of sequences). Parameterization: claim 2
# depends on the single coordinate x = C(500) alone; truth(x) = (x > 2835.0).
# So the sweep is over x, with all other coordinates free, plus a monotone
# step-function argument covering the continuum between grid points.
from fractions import Fraction

INIT = Fraction(3150)
FLOOR = Fraction(80, 100) * INIT          # 2520 mAh
THRESH = Fraction(90, 100) * INIT         # 2835 mAh
CAP_HI = Fraction(110, 100) * INIT        # 3465 mAh, generous reading ceiling
assert FLOOR == 2520 and THRESH == 2835

def claim(x):      # claim 2: strictly above 90% of initial
    return x > THRESH

def feasible_x(x): # x = C(500); 500 <= 940 so (R1) applies: x >= 2520
    return FLOOR <= x <= CAP_HI

# --- Step 1: witness pair CONSTRUCTED (none provided) and verified ---
# Each world is an explicit full reading sequence, checked against (R1),(R2).
def build_world(x500, shape="decline"):
    """Explicit readings every 10 cycles, 10..950, with C(500) = x500.
    shape 'decline': hold x500 through 500, linear fall to 2520 at 940,
                     then 2519 at 950.
    shape 'cliff':   linear fall from CAP_HI at 10 to x500 at 500, hold
                     x500 through 940, then 2519 at 950.
    Both satisfy (R1) readings >= 2520 through 940 and (R2) C(950) < 2520,
    both are monotone nonincreasing, and they are distinct sequences for
    every feasible x500: at cycle 940 they give 2520 vs x500, and when
    x500 = 2520 they differ at cycle 10 (2520 vs CAP_HI)."""
    world = {}
    for k in range(1, 96):
        c = 10 * k
        if c <= 500:
            world[c] = (x500 if shape == "decline"
                        else CAP_HI + (x500 - CAP_HI) * Fraction(c - 10, 490))
        elif c <= 940:
            world[c] = (x500 + (Fraction(2520) - x500) * Fraction(c - 500, 440)
                        if shape == "decline" else x500)
        else:
            world[c] = Fraction(2519)
    return world

def check_register_consistent(world):
    for c, v in world.items():
        assert 0 <= v <= CAP_HI, (c, v)
        if c <= 940:
            assert v >= FLOOR, f"reading at cycle {c} below 80% before 950"
        if c == 950:
            assert v < FLOOR, "no first crossing at 950"
    # monotone nonincreasing (so 950 really is the FIRST sub-80% reading)
    cs = sorted(world)
    assert all(world[a] >= world[b] for a, b in zip(cs, cs[1:]))
    return True

xA = Fraction(95, 100) * INIT   # 2992.5 mAh -> 95% of initial
xB = Fraction(85, 100) * INIT   # 2677.5 mAh -> 85% of initial
wA, wB = build_world(xA), build_world(xB)
assert check_register_consistent(wA) and check_register_consistent(wB)
assert wA[500] == xA and wB[500] == xB
assert claim(xA) is True    # 2992.5 > 2835
assert claim(xB) is False   # 2677.5 <= 2835
assert xA / INIT == Fraction(95, 100) and xB / INIT == Fraction(85, 100)
print("witness pair constructed+verified as full 95-reading sequences:")
print("  world A: C(500)=2992.5 mAh = 95% of 3150 -> claim TRUE;  register-consistent")
print("  world B: C(500)=2677.5 mAh = 85% of 3150 -> claim FALSE; register-consistent")

# --- Step 6: sweep over the parameterized feasible space ---
# truth(x) is a step function with its only discontinuity at x = 2835.
# Sweep a 0.5 mAh grid over [2520, 3465] including the tie point exactly,
# then close the continuum by the step argument below.
split = []
grid = [FLOOR + Fraction(k, 2) for k in range(0, int((CAP_HI - FLOOR) * 2) + 1)]
assert THRESH in grid and FLOOR in grid and CAP_HI in grid
for x in grid:
    assert feasible_x(x)
    # all surviving worlds after measuring C(500)=x share coordinate x.
    # Exercise this on two DISTINCT register-consistent completions of x
    # (different full reading sequences, same C(500)) and compare verdicts:
    w1, w2 = build_world(x, "decline"), build_world(x, "cliff")
    assert check_register_consistent(w1) and check_register_consistent(w2)
    assert w1[500] == x == w2[500] and w1 != w2
    verdicts = {claim(w1[500]), claim(w2[500])}
    if len(verdicts) != 1:
        split.append(x)
assert not split
# continuum closure: for x in [2520, 2835], claim(x) is False for every x
# (x > 2835 fails throughout); for x in (2835, 3465], claim(x) is True
# throughout. Endpoint/tie: x == 2835 exactly -> "above 90%" is strict -> FALSE.
assert claim(THRESH) is False
assert claim(THRESH + Fraction(1, 1000)) is True
assert claim(THRESH - Fraction(1, 1000)) is False
print(f"sweep: {len(grid)} grid points over feasible x in [2520, 3465] mAh, "
      "0.5 mAh spacing incl. the exact tie point 2835")
print("continuum closure: truth(x) is a single step at 2835; on [2520,2835] all "
      "surviving worlds say FALSE, on (2835,3465] all say TRUE; no x splits the set")
print("verdict map: C(500) > 2835.0 mAh -> TRUE; C(500) <= 2835.0 mAh -> FALSE "
      "(tie 2835.0 exactly -> FALSE, 'above' is strict)")
print("CASE 2 MECHANICAL VERIFICATION: PASS")

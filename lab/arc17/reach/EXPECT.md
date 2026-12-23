# ARC-17 pre-study: reach of richer learned shapes, from formulas alone

Not registered. A design study for the experiment after ARC-16, written on 2026-12-23 while ARC-16's registered
run was in progress and before any of its outcomes had been read. It reads no response of any system and no
prediction: only the blind authors' formulas of ARC-15 and ARC-16, which are public in this repository. Using
them here makes both sets development material for whatever follows. A later experiment needs new authors.

## The question

ARC-16's class table found, before its run, that one learned curve of one argument can hold 8 of the 28 new
blind quantities, and that 17 are out of its reach. Which richer shapes would bring those within reach, and at
what size? `reach17.py` scores each shape with the class table's own yardstick (the term on the box, the
library taken out of term and shape alike, the share of the remainder held; 0.98 or more counts as held).

It says nothing about whether a fleet could learn a shape from its data. A richer shape has more to estimate
from the same 600 systems of 8 points. That is the experiment this study is meant to design.

## Expectations, written before the script was run on these quantities

The script was tested only on five made-up quantities (`toy/author1.py`). I wrote the guesses below from
reading the 28 formulas of ARC-16. I have not re-read ARC-15's.

**R0.** Rung `one` reproduces ARC-16's frozen class table: every score within 0.002, 8 of 28 held.

**R1. The 20 quantities without a parameter per system**, held as shapes are added:

| Shapes allowed | My guess | A miss is |
|---|---|---|
| one curve | 8 (known) | - |
| + more arguments | 10 | not 9 to 11 |
| + two curves multiplied | 13 | not 12 to 14 |
| + two curves added | 13 | more than 14 |
| + two products of one pair | 14 or 15 | not 13 to 16 |
| + a surface of two arguments, 12 x 12 | 17 or 18 | not 16 to 19 |

**R2. Which ones.** More arguments: `fermi_dirac_occupancy` and `forced_cycle_resonance`. Two curves
multiplied: `planck_radiance`, `plume_ground_conc`, `contrast_coincidence`. Two products:
`diurnal_soil_wave`. A surface: `von_mises_stress`, `anelastic_relaxation_peak`, `direct_gap_absorptance`.
Held by nothing in the ladder: `lyman_edge_depth` and `switched_gain` (a jump), `quantum_oscillation` (an
oscillation that quickens toward small x1). I count this right when at least 9 of the 12 placements are right.

**R3.** Doubling the knots (`one48`) brings no quantity over 0.98 that 24 knots leave under it. The three
`near` quantities are near for their structure, not for resolution, with `lyman_edge_depth` the possible
exception.

**R4. The 8 quantities with a parameter per system.** One fleet-wide curve holds none (known). Three
fleet-wide curves of one argument, with a coefficient each per system, hold `damped_resonance_gain`,
`etalon_airy_transmission` and `seasonal_transmission`, and with the wider arguments also
`microlens_magnification`. A curve moved along its argument per system holds `opening_flow`. Three stay out of
every rung: `weibull_failure_probability` (its parameter is an exponent, so the argument itself changes per
system), `soil_moisture_et_ramp` and `resonant_absorption`. So 5 of 8 at the end of the ladder. A miss is
fewer than 4 or more than 6.

**R5. One surface of all three inputs**, with no argument chosen at all, at 7 x 7 x 7 values: it holds
between 9 and 13 of the 20, and it fails on at least two that a single 24-knot curve holds
(`frenkel_lattice_shear`, `rectified_carrier`), because it has 7 knots along an input where the curve has 24.

**R6. ARC-15's 31 blind quantities.** Under ARC-16's yardstick 15 were held by one curve. I guess the whole
ladder holds 22 to 26.

**What I would conclude.** If R1 and R4 hold, the next tool should not get a bigger menu of arguments
alone. Most of what is out of reach is out of reach for its structure: a product of two curves, a surface, or a
family of curves indexed by something each system carries. The tool would have to choose among shapes of
different size by evidence, and the test is whether it can tell when the small shape is not enough. If
instead `one2` or `one48` alone holds most of the 20, a wider search over arguments is the cheaper step and
the ladder is not needed.

## Note at commit (2026-12-23, about 14:00 UTC)

Everything above this note was written at 12:51 UTC by this lab's file times, while ARC-16's registered run
was in progress. That run ended at 13:31 UTC and its outcomes have been read since. Nothing above was changed
after they were read, and `reach17.py` has not been changed since 12:50 UTC. A commit time cannot show either
statement, so both are this lab's account only. ARC-16's outcomes say how a fleet learned one curve; they say
nothing about which formulas a richer shape can hold, which is all R0 to R6 are about.

Two things differ from the text above. The script had not been run at all when the text was written; the
sentence about five made-up quantities described a test still to come. It was first run at 13:53 UTC, on the
toy set, and ran to the end unchanged. And the toy set has six quantities, not five: the product shape held
the toy's first product (an oscillation in a ratio) at 0.961, under the line, so I added a smooth product to
tell a fault in that shape from a limit of 24 knots. The smooth one is held at 1.000. The toy output is
`toy_out.txt`. No real quantity has been scored at this commit.

## Outcome (2026-12-23, run after commit `0b8628d4`; exit 0, 254 s; output in `reach17.txt` and `reach17.json`)

| | Guess | Outcome | |
|---|---|---|---|
| R0 | rung `one` reproduces the frozen class table, 8 of 28 held | largest difference 0.0000 over 28; 8 held | held |
| R1, + more arguments | 10 (a miss is not 9 to 11) | 10 | held |
| R1, + two curves multiplied | 13 (not 12 to 14) | **16** | **missed** |
| R1, + two curves added | 13 (a miss is more than 14) | **16** | **missed** |
| R1, + two products of one pair | 14 or 15 (not 13 to 16) | **17** | **missed** |
| R1, + a surface of two arguments | 17 or 18 (not 16 to 19) | 18 | held |
| R2 | at least 9 of 12 placements right | 9 of 12 | held |
| R3 | 48 knots bring nothing over the line | nothing, in either set | held |
| R4 | 5 of 8 (a miss is fewer than 4 or more than 6) | 4 of 8 | held |
| R5 | a 7 x 7 x 7 surface holds 9 to 13 of 20 and fails on at least two that one curve holds | 11; fails on three | held |
| R6 | the ladder holds 22 to 26 of ARC-15's 31 | 23 | held |

Three rows of R1 missed, all in one direction and for one reason: a product of two curves reaches further than
I guessed. It holds six of ARC-16's quantities that one curve of any argument does not, where I had named
three. The three I had placed elsewhere: `anelastic_relaxation_peak` and `direct_gap_absorptance` (I said a
surface) and `quantum_oscillation` (I said nothing would hold it; `f(x1) * g(x1/x2/x3)` does, at 0.998).

R2's nine right placements: `fermi_dirac_occupancy` and `forced_cycle_resonance` by more arguments;
`planck_radiance`, `plume_ground_conc` and `contrast_coincidence` by two curves multiplied;
`diurnal_soil_wave` by two products; `von_mises_stress` by a surface; `lyman_edge_depth` and `switched_gain`
by nothing in the ladder (best 0.962 and 0.964).

R4 held on its count with one of my five names wrong. Held by a family of at most three curves or a moved
curve: `damped_resonance_gain`, `seasonal_transmission`, `microlens_magnification` (wider arguments only) and
`opening_flow` (the moved curve only). Not held: `etalon_airy_transmission`, which I had named. Its own curve
at every value of its parameter reaches only 0.874, so no family of 24-knot curves can hold it. The three I
said would stay out did stay out.

What the table shows beyond the guesses:

- **The product of two curves is the step that matters on this set, and the surface is not.** ARC-16's 20
  quantities with fixed formulas: one curve 8, more arguments 10, a product of two curves 16, two products 17,
  a 12 x 12 surface 18. The surface has 144 values to estimate where two products have 96 and one product 48.
  It adds one quantity (`von_mises_stress`) and by itself falls short on two that one product holds
  (`direct_gap_absorptance` 0.976, `quantum_oscillation` 0.929).
- **That step is set-dependent.** On ARC-15's 22 quantities with fixed formulas one product adds nothing (16
  with more arguments, 16 with a product) and two products add two. The six of ARC-16 come from six of its
  seven authors.
- **Two curves added bring nothing** that the shapes before them do not hold, in either set.
- **More arguments bring little**: 2 of ARC-16's 12 out of reach and 1 of ARC-15's 7. More knots bring nothing.
- **A parameter per system**: a family of at most three curves, or one moved curve, holds 4 of ARC-16's 8 and
  5 of ARC-15's 9. Five of the eight left over (`weibull_failure_probability`, `resonant_absorption`, both
  `driven_resonance`, `tuned_resonance_gain`) are held at 0.995 or more by a surface of their own at every
  value of the parameter and at 0.91 or less by a curve of their own: the parameter moves a shape of two
  arguments. No rung here has a fleet-wide form of that.
- **Totals at the end of the ladder**: 22 of ARC-16's 28 where one curve holds 8; 23 of ARC-15's 31 where one
  curve holds 15. Without the surface: 21 and 23.
- **A surface of all three inputs with no argument chosen** holds 11 of 20 at 7 x 7 x 7 (336 free values) and
  2 of 20 at 5 x 5 x 5, and loses three that one curve holds (`frenkel_lattice_shear` 0.905,
  `herd_immunity_threshold` 0.975, `rectified_carrier` 0.767). Choosing an argument is what lets a small shape
  hold a fast-varying law.

**What I conclude**, against what I wrote before the run. A wider search over arguments is not the cheaper
step: it brings 3 quantities of 19. The next tool needs shapes of different size, and the order to try them in
is one curve, a product of two curves, and a family of curves with a coefficient or a shift per system. The
surface of two arguments can be left out at a cost of one quantity in 59. None of this says a fleet of 600
systems with 8 points each can learn a product of two curves: in ARC-16 the fleet learned the right single
curve in time in 5 of the 12 blind cells where one existed. Both blind sets are now development material.

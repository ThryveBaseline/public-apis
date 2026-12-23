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

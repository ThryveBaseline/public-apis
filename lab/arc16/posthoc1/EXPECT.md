# ARC-16 post-hoc 1: the menu class with the library taken out

Written 2026-12-23, 13:44 UTC, after the registered outcome was read. Not registered. Committed before
`menu_out.py` was run; the script had only been checked for syntax.

## Why

The frozen class table (`../results/classes.json`) puts every law in two classes. Whether one learned curve can
hold it is measured with the library taken out of the law and of the curve. Whether the menu holds it is measured
with the library left in: the squared correlation of formula and law on the box. The two tests are not alike, and
the tool always has the library.

The registered run shows a case. The polariser law of author 1 is `x1*cos(x2)^2`, which is `x1/2` (a library
term) plus half of `x1*cos(2*x2)` (a menu formula). The table scores the menu at 0.000 for it and calls it "not
in the menu". In the run the menu arm adopted `x1*cos(1.99*x2)` in both window modes, and the analysis records
that member's agreement with the true term, library out, as 1.000. By the registered classes its cell counts in
E12b, the expectation that learning is ahead of the menu on laws the menu does not hold, and it is that
expectation's worst cell (-0.224).

## What the script does

From the formulas alone it scores the menu for all 44 quantities both ways, checks that the first way reproduces
the frozen table, lists the classes that change, and recomputes the expectations that use the menu class with
each way's classes. The registered verdicts stay those of `score16.py` with the frozen table.

## What is known before it runs

From `../results/analysis16.json`: the polariser law's menu member agrees at 1.000, library out. The lattice-shear
law's member `x2*sin(5.66*x3)` agrees at 0.990 to three places, against a line of 0.99. By hand, from the cells
printed in `../results/after16.txt` (section E): if the polariser law alone moves to the menu, E12b is about
+0.15 on every cohort and about +0.08 on the lab cohort alone; if the lattice-shear law moves too, about +0.15
and about +0.06.

## Expectations (p = my probability)

- **M0.** The first way reproduces the frozen table's menu score and formula for 44 of 44 quantities. If not, the
  output is not used.
- **M1.** `malus_polariser` changes to class menu. p = 0.95.
- **M2.** `frenkel_lattice_shear`: no prediction. The record puts it on the line.
- **M3.** Of the other 26 blind quantities, at most 2 change class in either direction (p = 0.7), and
  `arrhenius_rate` stays in the menu (p = 0.9).
- **M4.** Of the lab's 16 quantities, at most 2 change class (p = 0.6). Two of the lab's menu laws sit near the
  line by the frozen score (0.994 and 0.991), and taking the library out can move a score either way.
- **M5.** With the library taken out, E12b on every cohort is above its registered +0.110 (p = 0.85), and on the
  lab cohort alone it stays below +0.10 (p = 0.8).
- **M6.** With the library taken out, E12c (the menu's lead on blind cells in the menu) stays at +0.05 or more
  (p = 0.8).

## What I would conclude

If M1 and M5 hold: the registered E12b understates the learner on every cohort for a reason the class table
caused, and the statement that matters does not change. On the lab cohort alone the learner's lead over the menu,
on laws the menu does not hold and the fleet covers, is under the registered +0.10 by either set of classes. The
asymmetry would be a defect of the frozen classifier to repair in the next registration, not a rescue of E12b.

If many classes change (M3 or M4 fails): the class table's menu column is less trustworthy than the lab said, and
every statement in the results that splits cells by "in the menu" has to carry that.

## Outcome (appended 2026-12-23, 13:47 UTC; `menu_out.txt`, run once, exit 0, 2 minutes 22 seconds)

| | Expectation | Outcome | |
|---|---|---|---|
| M0 | the first way reproduces the frozen table | 44 of 44 | held |
| M1 | `malus_polariser` changes to menu | 0.000 to 1.000, by `x1*cos(2*x2)` | held |
| M2 | `frenkel_lattice_shear`: no prediction | 0.989 to 0.990, stays under the line of 0.99 | |
| M3 | at most 2 of the other 26 blind quantities change; `arrhenius_rate` stays | none changes; it stays (1.000) | held |
| M4 | at most 2 of the lab's 16 change | 1: `hill4_ratio` leaves the menu (0.994 to 0.949) | held |
| M5 | E12b rises on every cohort and stays under +0.10 on the lab cohort alone | +0.110 to +0.153; +0.042 to +0.082 | held |
| M6 | E12c stays at +0.05 or more | +0.256 on 2 cells to +0.212 on 4 cells | held |

Two classes of 44 change. The blind change moves the registered E12b's worst cell out of it. The statement that
matters is the same by either set of classes: on the lab cohort alone, the learner's lead over the menu on laws
the menu does not hold and the fleet covers is under the registered +0.10 (+0.042 registered, +0.082 with the
library taken out). The registered verdicts are unchanged.

Not predicted: with the library taken out the menu comes near three more blind laws it does not hold by the
frozen score: `fresnel_reflectance` 0.980, `ricker_two_generations` 0.921 and
`anelastic_relaxation_peak` 0.920 (frozen scores 0.845, 0.000 and 0.000). None reaches 0.99. And one of the lab's own
"menu" laws, `hill4_ratio`, is in the menu only with the library's help: its two covered cells of COVER move into E7b,
which goes from +0.352 on 9 cells to +0.300 on 11.

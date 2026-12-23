# ARC-16 post-hoc 2: expectations, written before the tool is run on the four late quantities

Written 23 December 2026, 14:40 to 14:50 UTC. Append-only after the commit that first holds it.

## What is known before the run

Everything in `../RESULTS.md`. The class table and the reach table for the four quantities, both from the
formulas alone (`classes_late.json`, `reach_late.txt`):

| quantity | menu | one curve holds | class | covered: shared, spread | a richer shape that holds it |
|---|---|---:|---|---|---|
| `michaelis_menten` | in the menu (1.000, `x1/(0.8+x1)`) | 1.000 | curve | 0.00, 0.78 | not needed |
| `debye_loss_peak` (a parameter per system) | no (one formula 0.383; a family with a dial per system 0.983) | 0.050 | beyond | 1.00, 0.69 | a curve of `x1` for each system (0.998) |
| `gaussian_beam_spot` | no (0.000) | 0.385 | beyond | 1.00, 0.72 | a product of two curves (1.000) |
| `damped_standing_wave` | no (0.000) | 0.774 | beyond | 0.00, 0.77 | a product of two curves (0.999) |

The library alone holds 0.93 of `michaelis_menten`, so what any arm can add there is small. Coverage for a law
of class beyond is the coverage of its best single argument and says little.

Two things about this cohort before any number:

- **It has no cell in E12b's class.** The one law a curve can hold is in the menu. This run cannot add to or
  take from ARC-16's weakest blind result.
- **It has the one kind of cell ARC-16's blind laws lacked:** a law in the menu whose argument a shared window
  does not cover (`michaelis_menten`, shared). On the lab's own laws that is where the menu led the learner by
  +0.273 (E7c). No blind law tested it.

## Expectations (p = my probability that the statement holds)

All on the second half of the stream, hit rate outside the window, as in the registered scoring.

- **L0.** The shuffled control adopts no curve in either mode. p = 0.90.
- **L1a.** On the six cells of class beyond, NAME - BASE reaches +0.10 in none. p = 0.55. The cell most likely
  to break this is `damped_standing_wave` with windows spread, where one curve holds 0.77 of the law (my
  probability that it reaches +0.10: 0.2).
- **L1b.** Over those six cells NAME - BASE is at most +0.05, mean over systems. p = 0.80.
- **L2.** `michaelis_menten`, windows spread: NAME - BASE is at least +0.05. p = 0.50. The class table says
  "curve, covered", which is where ARC-16's blind gain was; against that, the library already holds most of
  this law.
- **L3a.** `michaelis_menten`, shared window: the menu is ahead of the plain learner, SYM - LEARN at least
  +0.05. p = 0.50.
- **L3b.** The same cell: LEARN - BASE is at most +0.10 (a curve says nothing where the fleet has not been).
  p = 0.80.
- **L4.** `michaelis_menten`, both modes together: the menu keeps a lead over the named learner, SYM - NAME at
  least +0.05 (E12c's statement, on a second law the menu holds). p = 0.50.
- **L5.** `debye_loss_peak`: no arm (SYM, LEARN, NAME, ALL) gains +0.10 over BASE in either mode. p = 0.55.
  The menu's family with a dial for each system is the arm that could.
- **L6a.** Over every system of the stream, NAME is not ahead of the menu in either mode (NAME - SYM at most
  0). p = 0.55.
- **L6b.** Over every system, both ways together beat the menu by less than +0.03 in both modes (E12a's
  failure repeats). p = 0.75.
- **L7.** `damped_standing_wave`, shared window (class beyond, not covered): NAME - BASE stays above -0.05.
  p = 0.60. In ARC-16 the learner did harm in cells like this one.

My probabilities add up to 7.0 of 11.

## What I would conclude

- L1 holds and L2 fails: on this cohort the frozen tool adds nothing over doing nothing. That would agree with
  ARC-16's main limit, reach, and with what the author set out to do. It would not be news.
- L1a fails on the product law: a curve that holds three quarters of a law is worth more than the class line
  "beyond" says, and the next class table should not put 0.77 and 0.05 in one class.
- L3a holds: the half of the two-by-two table that ARC-16 could not test on blind laws (the menu leads where
  it holds the law and the fleet does not cover the argument) has one blind cell in its favour. One cell.
- L3a fails with the menu gaining nothing either: the cell was too easy for BASE to tell the arms apart, and
  it says nothing about the quadrant.
- L5 fails through the menu: a dial per system is a way of growing the learner does not have, and ARC-17's
  family of curves has a formula-based rival to beat.
- Whatever happens, three of the four are the pre-study's targets (two products, one curve per system), and
  they go into ARC-17's development set as laws the designer has seen.

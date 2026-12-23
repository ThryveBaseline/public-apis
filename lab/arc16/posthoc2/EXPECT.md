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

## Outcome (appended 23 December 2026, 15:10 UTC)

`late16.sh` ran once, 14:40:51 to 15:02:18 UTC, every step exit 0 (`results/run_log.txt`). The frozen hash list
verified before and after, and the class table came out the same as the committed one. Outputs are in
`results/`; `results/late16.txt` holds every figure below unless another file is named. The frozen
`score16.py` was also run; most of its lines read n/a because the lab's streams were not built.

**8 of 11 expectations hold. My probabilities added up to 7.0.**

| | p | outcome | figure |
|---|---:|---|---|
| L0 control adopts nothing | 0.90 | holds | 0 of 2; best evidence 4.6 and -0.6 against 14.7 |
| L1a no cell of class beyond reaches +0.10 (NAME - BASE) | 0.55 | holds | 0 of 6 |
| L1b those cells, mean | 0.80 | holds | -0.005 |
| L2 `michaelis_menten`, spread: NAME - BASE at least +0.05 | 0.50 | **fails** | +0.020 [-0.002, +0.044] |
| L3a `michaelis_menten`, shared: SYM - LEARN at least +0.05 | 0.50 | holds | +0.131; interval of LEARN - SYM [-0.271, +0.004] |
| L3b the same cell: LEARN - BASE at most +0.10 | 0.80 | holds | +0.071 [-0.031, +0.171] |
| L4 `michaelis_menten`, both modes: SYM - NAME at least +0.05 | 0.50 | holds | +0.135 |
| L5 `debye_loss_peak`: no arm gains +0.10 | 0.55 | **fails** | largest +0.222; SYM - BASE +0.202 [+0.087, +0.318] shared, +0.131 [+0.050, +0.212] spread |
| L6a every system: NAME not ahead of SYM | 0.55 | holds | -0.064 [-0.101, -0.026] shared, -0.042 [-0.065, -0.021] spread |
| L6b every system: ALL - SYM below +0.03 | 0.75 | holds | +0.006 [-0.010, +0.023], +0.000 |
| L7 `damped_standing_wave`, shared: NAME - BASE above -0.05 | 0.60 | **fails** | -0.102 [-0.168, -0.044] |

### What the three failures show

- **L2. A law one curve can hold, with its argument covered, and no gain.** The class table gave
  `michaelis_menten` 1.000 for one curve of `x1` and coverage 0.78 with windows spread. The learner adopted a
  curve of `x1` only at 400 systems (cross-fitted evidence 23.9), so for the first third of the scored half it
  held none; at the end that curve held 0.557 of this law, 0.423 of `debye_loss_peak` and 0.391 of `damped_standing_wave`. Three of this author's four laws are
  functions of `x1`, alone or times something else, and the tool held one curve of `x1` for all of them; its
  best further candidate stood at 13.2, under the threshold of 14.7. The class table weighs each law by
  itself and cannot see laws that share an argument. That the shared argument is the cause of the missing
  gain is my reading of the record. It was not tested.
  The menu gained +0.210 [+0.132, +0.293] on the same cell. It did not adopt the law's own formula. It adopted
  the family `x1*exp(-t*x1)` at the first search, and its member `x1*exp(-0.771*x1)` agrees with the law at
  0.993 once the library is taken out (`results/analysis16.json`, field `right`).
- **L5. The menu reached a law with a parameter per system.** The same family, with three dial values, was
  adopted at the first search in both modes (evidence 115.7 and 30.8) and gained +0.202 and +0.131 on
  `debye_loss_peak`. The class table had scored that family at 0.983, under its line of 0.99, and so called
  the law out of the menu's reach. The line was too strict here. The learner gained +0.009 and +0.023.
- **L7. Harm outside the window.** On `damped_standing_wave` with a shared window the learner raised the hit
  rate inside the window from 0.305 to 0.541 and lowered it outside from 0.137 to 0.032 (LEARN - BASE -0.105
  [-0.171, -0.044]). ARC-16 saw the same in its uncovered blind cells of class near or beyond: the interval of
  LEARN - BASE lay below zero in 5 of 8. I gave this 0.4 and should have given it more.

### What I conclude

- **On this cohort the learner adds nothing and the menu adds a little.** Every system, outside the window:
  LEARN - BASE -0.011 [-0.042, +0.021] with a shared window and +0.004 [-0.004, +0.012] with windows spread;
  SYM - BASE +0.057 [+0.019, +0.097] and +0.046 [+0.022, +0.069]. On the first outside cohort it was the other
  way round with windows spread (learner +0.093, menu +0.002), through one law. Two outside cohorts, one
  stream each, point in opposite directions, each through one or two laws. Neither is an estimate of what the
  tool does on laws in general, and this author wrote three of the four to defeat it.
- **The quadrant ARC-16 could not test on other people's laws has one cell in its favour.** Where the menu
  holds the law and a shared window does not cover the argument, the menu led the plain learner by +0.131.
  The interval of the difference reaches zero (+0.004). One cell of 45 systems.
- **E12b is untouched,** as stated before the run: this cohort has no cell in its class. No verdict of
  `../RESULTS.md` changes.
- **Both ways together again equalled the menu** (ALL - SYM +0.006 and +0.000). With the menu's terms
  adopted first, the learner adopted one curve in one mode and none in the other.
- **The naming record adds three more loose names.** Names were taken at agreement 0.802 and 0.822, and a
  curve with a multiplier, `x3*f5(x1*x3)`, was named `log(x1)` at agreement 0.905 and 0.935.
- **For ARC-17.** The cohort gives three things to design against: laws that share an argument (what a
  family of curves of one argument is meant for); a formula family with a dial per system as the rival that
  any learned family must beat; and harm outside the window, which a larger shape can only make worse unless
  the tool knows where its shape was learned. All four quantities are now development material.

### Limits

One author, four quantities, one stream of 600 systems, one seed, eight cells of 40 to 53 systems. The author
knew what the tool does. I wrote the expectations after ARC-16's outcome. The intervals are the frozen
analysis's, by resampling systems within a cell; they do not cover the choice of seed or of author.

## Correction (appended 23 December 2026)

Two times in this file are wrong. I wrote both without looking at the clock; the commit times are the record.

- The top line says the expectations were written "14:40 to 14:50 UTC". They were written between 14:32 UTC
  and 14:40:03 UTC, when they were committed as `ad3e0ac8`. The run started after that commit was pushed; its
  first step ended at 14:40:51 UTC (`results/run_log.txt`).
- The outcome block is headed "appended 23 December 2026, 15:10 UTC". It was appended between 15:02:18 UTC
  (the end of the run) and 15:04:17 UTC, when it was committed as `f2d03be5`.

The order of events is as stated: expectations committed, then the run, then the outcome. Nothing else in
the file changes.

# ARC-13 post-hoc 2: suppressing one rule's table writes on the registered stream

Written and committed before `posthoc2.py` is run on the registered stream. Nothing here was registered in
`../PREREG.md`. The script was debugged only on the development rehearsal (made-up rules, development seed).
Append-only after this commit.

## Why

Post-hoc 1 (`../RESULTS.md` section 13) read the half-learned rule this way: the two single-law rules, nim_sum
and abs_gap, take each other's problems in the tables. Its evidence was streams with kinds removed. An outside
review of that section made three points, and this lab accepts all three:

1. Removing a kind shortens the stream and changes everything else the tool learns, so those comparisons show
   the effect of deleting a kind, not of table interference alone. The review proposed the control run here:
   keep the registered stream and its clock, suppress only the competing rule's table writes, and score the
   same sequences and positions.
2. "Alone" in that section still included the grammar's kinds and the rules in the language.
3. "Three transitions cannot say which" was asserted, not measured. Two laws that agree on 31 of 49 cells can
   still be told apart by a problem that shows one of the other 18.

## What is run

The frozen tool, unchanged, replayed over the registered new-blind stream (same seed, no new seed spent), once
for each arm. In a muted arm the sequences of the chosen rules are read, predicted and learned from as always,
except that they are never written into the tables. The labels choose which writes to suppress and reach nothing
else. Every arm is scored on the same sequences: each target's sequences in the last quarter of the stream.

- BASE: nothing muted.
- MUTE-abs_gap, MUTE-nim_sum: that rule's writes suppressed.
- MUTE-CONTROL: the writes of the first-order rule outside the language with the most sequences in the stream.
- MUTE-BEYOND: the writes of all fifteen rules beyond both mechanisms.
- ONLY-nim_sum, ONLY-abs_gap: every write suppressed but that rule's.

With no replay: the cells where the two laws differ ("telling" cells), and how many of each rule's sequences show
a transition on one.

## Expectations (p = this lab's prior)

BASE is 0.408 on nim_sum and 0.827 on abs_gap if the replay holds.

| | expectation | p |
|---|---|---:|
| E1 | BASE reproduces the stored predictions (largest difference at most 1e-6) and the same tables-in-charge flags. If not, nothing below is evidence. | 0.95 |
| E2 | **Table interference from the other single-law rule.** MUTE-abs_gap raises nim_sum by at least 0.10. | 0.60 |
| E3 | MUTE-nim_sum raises abs_gap by at least 0.03. | 0.55 |
| E4 | **The control does little.** MUTE-CONTROL moves nim_sum by less than 0.08 and abs_gap by less than 0.05, either way. | 0.55 |
| E5 | MUTE-BEYOND raises nim_sum by at least 0.10 (post-hoc 1 saw +0.21 when those rules were removed). | 0.65 |
| E6 | MUTE-BEYOND lowers abs_gap (post-hoc 1 saw 0.731 against 0.827 when those rules were removed). | 0.50 |
| E7 | **A rule that alone writes the tables is learned.** ONLY-nim_sum gives nim_sum at least 0.85, and ONLY-abs_gap gives abs_gap at least 0.85. | 0.60 |
| E8 | **Most problems can tell the two laws apart.** At least 60% of the sequences of each rule show a transition on a telling cell. | 0.80 |
| E9 | Of the nim_sum sequences filed in a table whose commonest rule is abs_gap, at least half show a telling cell. | 0.50 |

E6 and E9 are coin flips and are written down so that neither outcome can be read as predicted afterwards.

## What each outcome would change

- E2 failing: abs_gap's table writes are not what holds nim_sum back on the registered stream. Post-hoc 1's
  +0.35 would then be the effect of deleting a kind, as the review warned, and section 13's reading would be
  withdrawn in a correction block.
- E2 holding and E4 holding: the interference is specific to the competing rule.
- E2 holding and E4 failing: muting any busy rule helps about as much, so the cause is crowding in general.
- E8 holding: the sentence "three transitions cannot say which" is wrong as written and will be corrected. If E9
  also holds, problems that could have told the laws apart were misfiled anyway, which points at the join rule
  (a table that does not yet know a cell cannot be contradicted on it) and not at the problems.
- E7 failing with E2 holding: suppressing writes is not the same as removing a kind. The clock keeps counting
  every sequence, so a table's share of what has been seen stays small.

## Limits known before the run

One stream, one seed, one pair of confusable laws. The targets' last quarter holds about 60 sequences each. The
tool's state other than the tables still differs between arms downstream of the first suppressed write, because
a sequence that ends with a table in charge is not passed to memory. The expectations are written by the lab
whose reading is under test, after it had seen post-hoc 1.

## Addendum: paired counts by problem (written after the results above, and after an outside review of them)

The review would sign "no observed gain on this particular stream; paired accuracy change -0.04069 across the
same 55 abs_gap problems". It would not sign "gains nothing", which is what section 14 of RESULTS.md says, and
it noted that an interval containing zero would not establish equivalence either. It asked for the paired
changes by problem, with wins, ties and losses, and for the assumptions of any resampling to be stated.

`paired2.py` replays four of the arms above and compares the same last-quarter problems one by one. It is
committed with this addendum before it is run. It changes no frozen file and uses `posthoc2.py` as it stands.

| | Expectation | p |
|---|---|---:|
| E10 | The replay reproduces the committed figures: the mean change by problem equals +0.14209 for nim_sum with abs_gap's writes suppressed and -0.04069 for abs_gap with nim_sum's suppressed, to five decimals. | 0.95 |
| E11 | nim_sum with abs_gap's writes suppressed: more problems gain than lose, and the sign test on the problems that changed gives p below 0.05. | 0.65 |
| E12 | abs_gap with nim_sum's writes suppressed: the sign test does not reach 0.05. | 0.75 |
| E13 | The control (exp_of_state's writes suppressed) reaches 0.05 on neither rule. | 0.70 |

Whatever the outcome, the sign test and the resampled interval treat problems as exchangeable. They are not:
the tool learns as it reads, so a later problem's prediction depends on earlier ones. The figures will describe
this one stream. Independent streams, with the learning replayed in each arm, are the unit for any wider claim,
and none is run here. The review also noted that suppressing writes changes the tool's other state downstream,
so these arms measure the effect started by suppressing the writes, not the tables' direct effect with all
else held fixed. That limit was already in the section above and stands.

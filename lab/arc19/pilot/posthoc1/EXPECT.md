# ARC-19 pilot, post-hoc 1: expectations, written before `read19.py` is run

Written 2026-12-24 09:51 UTC, after `../score19_out.txt` was read and before `read19.py` has been run on
anything. I have read the scorer's output and the readers' hand-back messages. I have not opened any
`answers.csv` by eye. Everything here is post-hoc and decides nothing; the pilot's decision rule is applied to
the scorer's figures as written in `../PILOT.md`.

## Why these readings

The scorer gave the numbers-only arm +0.286 against SMOOTH, where the best single shape for every dataset is
+0.067 and the learner's criterion picks -0.389. I expected about 0. Three explanations, which the readings
try to tell apart without asking any reader anything:

1. **Memory.** These are public datasets and the numbers are in their own units. The numbers-only readers named
   a dataset in 12 to 17 of 36 cases. A reader who knows the dataset may know how the series goes on.
2. **A prior.** Most answers are slowing shapes. A rule that keeps the criterion but only among slowing shapes
   might do as well, with no reader.
3. **Reading the window.** The reader sees something in the first few points that the criterion does not use.

## Expectations

| | statement | my probability |
|---|---|---|
| E1 | numbers-only answers that name no dataset are still ahead of SMOOTH on average (above 0) | 0.80 |
| E2 | numbers-only answers that name the right dataset have an advantage at least 0.10 above those that name none | 0.45 |
| E3 | at least half of the numbers-only answers that name a dataset name the right one (after judging the unmatched list by eye) | 0.55 |
| E4 | the criterion among slowing shapes only is above 0 against SMOOTH | 0.70 |
| E5 | the criterion among slowing shapes only reaches +0.20 (about two thirds of the numbers-only arm) | 0.10 |
| E6 | numbers-only answers are among the best 5 of the 35 shapes in at least 0.30 of answers | 0.50 |
| E7 | the reader's own dial is worth at least +0.05 over the criterion's dial in the family the reader chose (numbers-only arm) | 0.55 |
| E8 | without the two highest and the two lowest datasets the numbers-only arm is still at least +0.15 | 0.75 |
| E9 | without two datasets at each end, K minus N is inside -0.03 to +0.03 | 0.60 |
| E10 | the numbers-only readers' mean stated confidence is above the share of their answers that beat SMOOTH | 0.50 |

Sum of the probabilities: 5.50.

## What each outcome would mean

- E1 fails, or E2 holds with E3: memory carries a good part of it, and the pilot says little about choosing a
  law for a series the reader has not met.
- E5 holds: a rule does it and the reader is not needed.
- E1 holds, E2 fails and E5 fails: the readers do something neither memory nor the slowing prior explains, on
  these 36 seen datasets. That would be worth one registered test, on series the readers cannot have met.

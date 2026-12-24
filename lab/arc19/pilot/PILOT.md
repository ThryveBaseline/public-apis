# ARC-19 pilot: beyond the window, does knowing what the quantity is choose the law?

A pilot, not a registered test. Its datasets are ARC-18's 36 one-input datasets, all of which I have seen with
their outcomes. It can stop the idea cheaply or say that a registered test on fresh datasets is worth its cost.
It cannot confirm anything.

## Where it comes from

ARC-18's registered expectation about windows at the start of every series failed (A9). On two datasets the
learner adopted a curve on strong evidence inside the windows and was wrong by 30 to 50 times the spread of the
window outcomes beyond them. The evidence it weighs is computed where the windows are.

A scratch study after that outcome (`ceiling/`, exploration, no expectations written first) fitted the frozen
learner's straight line in a transformed input g(u), for 35 shapes of g from seven families, on the same 36
start-of-series cells. Against the classical smoother SMOOTH, in mean log error ratio over datasets:

| choice of shape | against SMOOTH |
|---|---|
| the best of the 35 for each dataset, with the answers in hand | +0.433 [+0.272, +0.599] |
| one fixed shape for all, the best such (saturating, dial 0.2), in hindsight | +0.067 [-0.139, +0.262] |
| a shape drawn at random | -0.161 |
| the shape with the highest criterion inside the windows | -0.389 [-0.784, -0.059] |

So some shape extrapolates much better than the smoother on most datasets, and the data inside the windows
do not say which. Both figures are in sample, and the first is a minimum over 35.

## Question

Can a reader who is told what the quantity is choose a shape that extrapolates better than SMOOTH, better
than the same reader shown only the numbers, and better than the same reader given a wrong description?

## Prior art (search summaries only; no paper was read)

Language models proposing equation forms from a description of the variables, with numeric fitting, are
established: LLM-SR (Shojaee et al., ICLR 2025) reports that the descriptions matter and that its equations
generalise better out of domain; Li, Fox and Goodman (2024) have a model propose statistical models from a
dataset description; conference abstracts in pharmacometrics report model-guided choice of tumour-growth and
pharmacokinetic structural models; "Context is Key" (Williams et al., ICML 2025) is a forecasting benchmark
where the text is needed. This pilot claims no new method. What it adds for this lab is three things those
summaries do not show for small noisy fleets of real systems: a strong classical smoother as the rival, a
numbers-only arm, and a swapped-description arm.

## Design

- **Cases.** For each dataset, what a forecaster standing at the end of the window has: the first N
  observations of up to 10 subjects in the file's own units, the fleet mean at each known position, and the
  range of the input over which predictions are wanted (`tools/windows.py`). No later observation is shown.
- **Descriptions.** A fresh assistant instance read the text of each dataset's public documentation page and
  wrote 2 to 5 sentences on what the subjects, the input and the outcome are, leaving out names, citations,
  column names, sample sizes and anything about how the outcome behaved (`describer/BRIEF.md`).
- **Arms.** K: description and numbers. N: numbers only. S: numbers with another case's description, by a
  fixed derangement (`build_cases.py`, seed 19). Three fresh instances an arm, each confined to its own
  folder, without network, answering all 36 cases.
- **Answer.** One shape from the menu of 35 (`MENU.md`), a probability that the shape beats a flexible
  smoother beyond the window, and the dataset's name if the reader believes it recognises it.
- **Scoring.** A lookup in the saved fits of every shape (`score19.py`; no new fit): log(SMOOTH's error / the
  shape's error) on root mean squared error beyond the window, errors floored at 0.001; for each dataset the
  mean over an arm's readers; the mean over datasets with a 95% interval from 2,000 resamples of datasets
  (seed 19). An answer not in the menu counts as the line.
- **The switch.** The same, but with SMOOTH standing wherever the reader's probability is under 0.5.

## Expectations, written before any reader was asked

| | statement | probability |
|---|---|---|
| P1 | K against SMOOTH is above 0 | 0.60 |
| P2 | K against SMOOTH is at least +0.10 | 0.30 |
| P3 | K minus N is at least +0.05 | 0.35 |
| P4 | K minus S is at least +0.05 | 0.45 |
| P5 | N against SMOOTH is above 0 | 0.50 |
| P6 | K is above the best fixed shape's +0.067 | 0.40 |
| P7 | every arm is above the random shape's -0.161 | 0.85 |
| P8 | K's three readers choose the same family in at least half of the cases | 0.45 |
| P9 | most K readers say they recognise the dataset in at least 9 of the 36 cases | 0.40 |
| P10 | K with the switch is at least K without it | 0.50 |

Why I do not expect much: many of the 36 are economic or administrative panels by year, where knowing what
the quantity is gives no law; a reader shown only numbers will mostly pick slowing shapes, which is what the
best fixed shape already is; and the menu has shapes that fail badly when wrong (a steep power or an early
logistic), so one confident mistake costs more than several good choices earn.

## What the pilot decides

- If K minus N is at least +0.05 and K against SMOOTH has an interval above 0: write a registered test on
  datasets chosen by others after a freeze, with these three arms.
- If K is above 0 but K minus N is under +0.05: the gain, if any, is a general prior for slowing shapes and
  not knowledge of the quantity. A fixed shape does that without a reader. Stop.
- If K is at or below 0: stop.

## Limits known before the run

- All 36 datasets are seen, the menu and its dials were set after seeing which shapes do well on them, and
  the ceiling figures are in sample. Nothing here is a test.
- The datasets are public teaching datasets. A reader may recognise one and recall its later values and not
  reason from what the quantity is. The answer asks for the name; cases are reported apart by it. That
  catches recognition a reader reports, not recognition it does not.
- The readers and the describer are instances of the same assistant family as the author.
- The fitter's form is level plus slope times g(u) for each subject. A dataset whose law is not of that form
  for any g in the menu cannot be helped by any reader.
- Three readers an arm; the interval resamples datasets, not readers.

## State when this file was committed (2026-12-24 09:12 UTC)

- The ceiling study is done (`ceiling/`, `ceiling/report.txt`): exploration after ARC-18's outcome, with no
  expectations written first. It is what the table at the top quotes.
- The window files are built (`windows/`). The descriptions are written (`descriptions/`) by one fresh
  instance working from `describer/BRIEF.md` and the page texts; I read all 36 and changed none. It reported
  that five pages do not explain the input or the outcome (cases 008, 011, 014, 032 and 034); those
  descriptions say so.
- The expectations above were written before the descriptions came back and were not changed after I read
  them. About half of the 36 cases turn out to be panels by calendar year.
- No reader has been asked. The readers' folders are built by `build_cases.py` after this commit, and their
  answers are scored by `score19.py`, which was checked beforehand on three made-up answer files: the best
  shape in hindsight, one fixed shape, and the shape with the highest criterion give +0.433, +0.067 and
  -0.389, the figures of `ceiling/report.txt`.

## Files

- `MENU.md`: the 35 shapes, as the readers see them.
- `tools/law_ceiling.py`, `tools/ceiling_report.py`: the ceiling study. `tools/windows.py`: the window files.
  `tools/doctext.py`, `tools/doclist.txt`: the page texts, taken from the public index at the commit ARC-18
  pinned (the texts themselves are not committed).
- `ceiling/`: one file a dataset with the error of every shape beyond the window, and `report.txt`.
- `windows/`, `descriptions/`, `describer/BRIEF.md`.
- `build_cases.py`, `score19.py`.

## Note written before any answer was opened or scored (2026-12-24 09:35 UTC)

The swapped arm did not work as designed, and this is known from the readers' own hand-back messages, not
from their answers. Two of the three readers of arm S have handed back so far (the third and the six readers
of K and N are still working; no answers file has been opened). Both wrote that in every case the
description did not fit the numbers, that the descriptions looked shuffled between cases, and that they
chose shapes from the numbers and from the dataset they believed the numbers came from; one wrote that where
the numbers matched a description found in a different case file it used that description.

What this means, fixed here before the scores are seen:

- The fault is mine. Each S reader got all 36 cases in one folder, so all 36 true descriptions were in
  that folder, each attached to the wrong case. A reader can put them back. A swapped arm needs
  descriptions the reader cannot re-match: from datasets outside the reader's set, or one case to a reader.
- P4 (K minus S at least +0.05) no longer tests what it was written to test. It is scored as written, but a
  K minus S near zero now reads as "the readers undid the swap", not as "the description carries nothing",
  and a K minus S above +0.05 would be surprising rather than confirming.
- What arm S does show, whatever the scores: with a start-of-series window and a description, a reader can
  tell that the two do not belong together. That is the description carrying information about the
  numbers; it says nothing yet about the law beyond the window.
- After the answers are fixed, each S reader is asked one question: for each case, did the case's own
  description fit, and which case's description (if any) did it use. Their replies are saved as
  `readers/S<r>/used.csv`, beside the answers. This is added after the fact and decides nothing.
- The decision rule is unchanged: it uses K and N only.

## The follow-up question was not answered (2026-12-24 09:36 UTC)

The question to the two S readers ("which case's description did you use") was stopped by the platform
before either answered: it was classed as a request for the reader's own reasoning. No `used.csv` was
written by either reader, the question is not put again in other words, and the third S reader is not asked.
Both readers' answers files were written before the question was sent (09:34:56 and 09:35:06 UTC; the
question followed the commit of the note above, 09:35:38) and are unchanged. So what the S readers did with
the descriptions is known only from the two hand-back messages quoted above and from the `recognised`
column of their answers. No answers file has been opened yet.

## The third S reader's hand-back, recorded late (2026-12-24 10:36 UTC)

The audit of the result text found that no file held what the third reader of arm S wrote when it handed
back; the two notes above cover the first two only. Its message arrived at 09:47:44 UTC, after both notes
and before the answers were committed (09:48:08 UTC). It said that in most case files the description does
not match the numbers and appears to belong to a different case, that it chose shapes from the numbers plus
whichever description the data actually fit, and that its `recognised` column names the dataset the numbers
look like, not the one the file's text describes. So all three S readers wrote that the descriptions did not
fit (two in every case, one in most), and two of the three wrote that they used another case's description
where the numbers fitted it. This note is written after the scores and both post-hoc readings were seen; it
records a message and decides nothing.

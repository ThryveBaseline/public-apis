# ARC-16 post-hoc 3: one intervention on the naming rule

Written 23 December 2026, 15:20 to 15:30 UTC, before the changed tool was run on anything. Append-only after
the commit that first holds it. Not registered; no verdict of `../RESULTS.md` changes.

## Where it comes from

`../RESULTS.md` reports that naming cost up to 0.41 of hit rate in three cells, and that the record shows
worse curves rather than wrong names. I asked the outside reviewer which single intervention it would accept
as a test. Its answer, posted in the shared channel at 14:51 UTC: require the curve's own cross-fitted
evidence to be at the threshold before a name is taken, and change nothing else. It pointed out that the
tool already drops a curve under that threshold at the start of a search, but that the naming pass can
compute the evidence again after other terms have moved and then take a name without that floor. It added
that the test shows what naming an unsupported curve does, and does not by itself show that naming caused
the losses.

## The change

One line of `../tool16.py`, replaced in memory by `support16.py` (the file is not edited; the replacement is
asserted to apply exactly once):

    registered:  take_formula = nm is not None and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T
    here:        take_formula = nm is not None and cfj >= self.T and nm["ev"] >= self.T and nm["ev"] >= cfj - self.T

Agreement, the menu, the seeds, the streams and the scoring stay as registered. Only the NAME arm is run.

## What is known before the run (from `../results/analysis16.json`)

NAME took 120 names in the registered run; 8 of them while the curve's own evidence was under 14.7:

| stream, mode | names under the threshold (search: curve, its evidence, agreement with the formula) | registered NAME - LEARN, every system |
|---|---|---|
| COVERlo, spread | 100: `f3(x1/x2)` 2.1, 0.928; 200: `f1(x2/x3)` 0.9, 0.882; 600: `f3(x1/x2)` 8.6, 0.787 | -0.191 [-0.224, -0.159] |
| BLINDc, spread | 300: `f3(x1/x2)` 2.3, 0.673; 400: `f3(x1/x2)` 9.4, 0.001 | -0.023 [-0.041, -0.007] |
| COVER, shared | 200: `f4(x2/x3)` 12.7, 0.674 | +0.021 [+0.006, +0.038] |
| BEYOND, spread | 400: `x1*f3(x1+x2)` 14.0, 0.810 | +0.003 [-0.005, +0.013] |
| BLINDa, spread | 500: `f6(x1/x2)` 14.3, 0.801 | -0.003 [-0.013, +0.006] |

The largest loss (COVERlo, spread) is where the first two were taken, early, on curves with almost no
support. In that stream the plain learner dropped those two curves at the next search and the naming arm
dropped none. So the change bears directly on the largest loss. The loss in COVER, spread (-0.031) had no
name under the threshold and cannot move.

In every other stream and mode no name was taken under the threshold, so the changed tool takes the same
decisions as the registered one and must give the same predictions. Two of them are run as controls: SINGLE,
shared (12 names taken) and BLINDe, spread (1).

## Expectations (p = my probability that the statement holds)

Hit rate outside the window, second half, every system of the stream unless a cell is named.

- **S0.** Both controls reproduce the registered NAME predictions exactly (largest difference 0). p = 0.90.
  If this fails the comparison is not clean and nothing below is read.
- **S1.** COVERlo, spread: changed - LEARN is at least -0.05 (registered -0.191). p = 0.65.
- **S2.** COVERlo, spread: changed - registered NAME is at least +0.10. p = 0.65.
- **S3.** COVERlo, spread, the three cells that lost most (`exp_ratio`, `sin_diff`, `hill4_ratio`): changed -
  registered NAME is at least +0.20 in two of the three. p = 0.55.
- **S4.** BLINDc, spread: changed - LEARN is at least -0.01 (registered -0.023). p = 0.60.
- **S5.** COVER shared, BEYOND spread, BLINDa spread: changed within 0.02 of the registered NAME in all three.
  p = 0.65. (One name each, taken late or on a curve near the threshold.)
- **S6.** No changed stream and mode falls by more than 0.03. p = 0.70.

My probabilities add up to 4.7 of 7.

## What I would conclude

- S0 to S3 hold: in that stream, taking names for curves the fleet did not support caused most of the loss.
  This is by construction of the comparison (same data, same seeds, one changed rule), for one stream and one
  seed. The audit's reading "a name keeps a weak curve in place" would have one intervention behind it, and
  the floor goes into the next tool.
- S1 and S2 fail with the changed tool close to the registered one: unsupported names were not the cause
  there, and the loss comes from names taken on supported curves. The next single test would be a floor on
  agreement.
- S1 fails but S2 holds: part of the loss is from unsupported names and part is not.
- S6 fails: the names the change removes were doing some good, and the floor has a price.
- Either way the result says nothing about the blind verdicts, and E12b does not move: it compares NAME with
  the menu on cells this change touches at most slightly (BLINDa and BLINDc, spread).

## Correction (appended 23 December 2026, after the commit below and before any outcome was read)

The line at the top gives the time of writing as "15:20 to 15:30 UTC". That is wrong: I wrote it without
looking at the clock. This file was written between 15:04:17 UTC (the commit before it, `f2d03be5`) and
15:09 UTC, when it was committed as `7f9fb76b`; the commit time is the record. The run of the changed tool
was started at 15:09:52 UTC, after that commit was pushed. Nothing else in the file changes.

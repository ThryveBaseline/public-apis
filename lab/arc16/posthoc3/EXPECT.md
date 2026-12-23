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

## Outcome (appended 23 December 2026, 15:26 UTC; clock read when this block was written)

Run 15:09:52 to about 15:25 UTC on 4 processors, after the commit that holds the expectations (`7f9fb76b`). Every
frozen file verified against `../FREEZE.sha256` after the run (0 failures). The registered output used for the
comparison has the hash committed in `../results/test16.sha256`. Full record: `results/support16.txt`;
run log: `results/run_log.txt`.

| | expectation | p | outcome |
|---|---|---|---|
| S0 | both controls reproduce the registered predictions exactly | 0.90 | **holds**: largest difference 0 in both |
| S1 | COVERlo spread: changed - LEARN at least -0.05 | 0.65 | **fails**: -0.143 [-0.171, -0.116] (registered -0.191) |
| S2 | COVERlo spread: changed - registered NAME at least +0.10 | 0.65 | **fails**: +0.048 [+0.027, +0.071] |
| S3 | at least +0.20 in two of the three worst cells | 0.55 | **fails**: +0.044, +0.219, +0.062 |
| S4 | BLINDc spread: changed - LEARN at least -0.01 | 0.60 | **holds**: +0.000 (registered -0.023) |
| S5 | the other three within 0.02 of the registered NAME | 0.65 | **holds**: +0.004, -0.003, -0.000 |
| S6 | no changed stream and mode falls by more than 0.03 | 0.70 | **holds**: lowest -0.003 |

4 of 7 hold; my probabilities added up to 4.7. The three failures are one miss counted three times: all
three are about the same stream.

### What the comparison shows

- The comparison is clean. Where the registered run took no name under the threshold, the changed tool gives
  the same predictions to the last digit (S0). So every difference below comes from the one changed rule,
  on the same data and seeds.
- **In the stream with the largest loss, unsupported names account for about a quarter of it.** COVERlo, windows
  spread: the naming arm was 0.191 behind the plain learner; with the rule it is 0.143 behind. The gain of
  +0.048 has an interval clear of zero, so it is real, and it is small. Cell by cell against the plain learner
  the changed tool is still behind by 0.360 (`exp_ratio`), 0.195 (`sin_diff`) and 0.311 (`hill4_ratio`).
- **Where the rest comes from, by the record.** With the rule, 8 names were still taken in that stream, all on
  curves the fleet supported. Four of them are one curve named `sin(1.79*(x2-x3))` at four searches, at
  agreement 0.98 to 1.00. The other four agree with their curve at 0.76 to 0.93: `x1*sin(3.833*(x1-x3))`
  at 0.761, `sin(1.796*(x2-x3))` given to a curve of `x2/x3` at 0.787, `exp(-(x3/x2)^2)` at 0.925,
  `sin(0.8184*(x1/x2))` at 0.766. So the remaining loss sits with names that are supported but do not match
  their curve. That is a reading of the record. This run does not test it.
- **In the blind stream the rule removes the whole loss.** BLINDc, windows spread: with the rule no name is taken
  at all, the arm becomes the plain learner exactly, and the -0.023 is gone. The largest cell is
  `b51_herd_immunity_threshold`, +0.138 [+0.065, +0.214] over the registered naming arm.
- **The rule cost nothing where it applied to a single late name** (S5, S6): the three other streams move by
  0.004 at most.

### What I conclude

- The outside reviewer's rule is right as far as it goes and goes into the next tool: it never hurt, it removed
  one loss entirely and a quarter of the other.
- My reading in `../RESULTS.md` and in the audit, "a name keeps a weak curve in place", is at most a quarter of
  the largest loss. I gave 0.65 that it was most of it. It was not.
- What remains points at agreement: names taken at 0.76 to 0.93 on curves the fleet supports. A floor on
  agreement is the next single test, and it is not free. Of the 120 names the registered run took, 53 agreed
  with their curve at under 0.95, and some of those are right: in COVER, both window modes, the curve of
  `x1/x2` was named `exp(-0.79*(x1/x2))`, which is the form of that stream's law `exp_ratio`, at agreement 0.84
  to 0.91. Agreement compares the formula with the learned curve, so it is low when the name is wrong and
  also when the name is right and the curve is poor. A floor alone cannot tell the two apart.

### Limits

- One stream carries S1 to S3, on one seed. After the first changed decision the two runs take different
  paths (different curves adopted and dropped later), so each difference is the effect of the rule on the
  whole run and not of three names taken alone.
- Only the naming arm was run. The arm that runs learner and menu together was not.
- Nothing here bears on the blind verdicts of `../RESULTS.md`. E12b compares the naming arm with the menu on
  ten cells; this change touches two of their streams (BLINDa: -0.000, BLINDc: +0.023 over every system) and
  the registered figures stand as registered.

## Correction to the outcome block (appended 23 December 2026, 15:28 UTC)

The outside reviewer read the script before any outcome was posted and set a limit on how a small net
benefit may be read: it does not prove that unsupported names caused none of the loss, or that supported
names explain the remainder, because later changes in a run can offset each other. The number is the total
effect of this rule on these streams. That limit is right, and two of my sentences above go past it. The
original text stays; read it with these replacements.

- "In the stream with the largest loss, unsupported names account for about a quarter of it" should read: in
  that stream the rule's total effect is +0.048 of a loss of 0.191. How much of the loss the three unsupported
  names caused is not measured: after the first changed decision the run adopts and drops different curves,
  and those later changes are part of the +0.048.
- "My reading ... is at most a quarter of the largest loss" should read: the rule built on that reading
  recovered about a quarter of the largest loss as a total effect. That is not an upper bound on what
  unsupported names cost.
- The statement that the remaining loss "sits with names that are supported but do not match their curve"
  was already marked as a reading of the record and stays so.

The reviewer also gave its own probability for S1 before reading the outcome, having seen mine: 0.40 against
my 0.65. S1 failed. Its number was the better one.

## Second correction after the outside review (appended 23 December 2026, 16:10 UTC; nothing above is changed)

The outside reviewer read the outcome block and asked for one more narrowing. It is right.

- "It never hurt" and "the rule cost nothing where it applied to a single late name" say more than the run
  shows. What the run shows is S6: none of the five tested streams and modes fell by more than 0.03 against
  the registered naming arm. One of them fell a little: BEYOND, windows spread, -0.003 [-0.013, +0.006] on
  every system, and within it the systems the language already describes -0.014 [-0.034, +0.001] and
  `inv_mixed` -0.005 [-0.016, +0.000]. Each interval reaches zero, so the run does not show a loss there;
  it does not show the absence of one either. Five streams and modes on one set of seeds are not a statement
  about streams in general.
- The run log holds seven lines saying a part was written and how long it took. It does not hold captured
  exit codes for the parts; "every step exit 0" in my summary rests on the scoring step's exit code and on
  the seven parts being present and read, not on a recorded code for each.
- The reviewer checked 46 printed rows against the stored figures to rounding and found the two controls at
  zero difference at the stored precision. It did not audit the raw arrays or rerun anything, and says so.

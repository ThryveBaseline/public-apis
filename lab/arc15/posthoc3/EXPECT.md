# ARC-15 post-hoc 3: does a wider first screen remove the largest miss?

Not registered. Written after the registered results, post-hoc 1 and post-hoc 2 had been read, and committed
with `posthoc3.py` before the script was run on a registered stream. This file is append-only.

## Why

Post-hoc 2 located the largest miss (noise 0.03, windows spread, the kind whose term is `sin(3.3 x3)`) in the
first screen of the search. The screen ranks 698 families on the coarse grid of their dials and keeps 12. At
the first search the right family stood at place 19 and its stand-in `x3 cos(t x3)` at place 12, although the
right family had more evidence than the stand-in on the finer grid (128.7 against 92.9 for the best members)
and on a full scan of the dial (256.1 against 135.0). The stand-in was adopted, and after that the right
term stayed above the threshold only on a range of the dial 0.11 wide, between two members of the finer grid.

That is a reading of where the evidence lay. Whether the screen caused the miss is a question about an
intervention: widen the screen, change nothing else, and see whether the right term is adopted and the
predictions recover.

## What the script does

It runs one arm of the registered tool on that stream with the number of families the first screen keeps set
to a given value. The number is an argument of the tool's constructor; no registered file is changed. It
scores as the registered analysis does.

Three runs: INV with 12 (must reproduce the stored predictions), INV with 24, NULL with 24.

## What had been seen when this was written

- Every registered output, post-hoc 1 and post-hoc 2 in full. The value 24 was chosen after seeing that the
  right family stood at place 19. This is a test of the cause of one miss on one stream. It is not a tuned
  setting and not a proposal for the tool.
- The script with 12 on one rehearsal stream (development seeds), where it reproduced the stored predictions
  with a largest difference of 0.

Nothing of this script on a registered stream had been seen.

## Expectations (p = this lab's prior)

- **R1** (validity). INV with 12 reproduces the stored predictions of the registered run: largest difference 0.
  If it does not, the other two runs are not read as evidence about the registered run.
- **E8** (p 0.85). INV with 24: at its first search the tool adopts a member of `sin(t x3)` with its dial
  within 0.02 of 3.3 and does not adopt `x3 cos(t x3)`; the outside hit rate on that kind is at least 0.70
  (stored: INV 0.193, GIVEN 0.857).
- **E9** (p 0.60). INV with 24: the outside hit rates of the other two kinds that miss a term are within 0.05
  of the stored INV values.
- **E10** (p 0.90). NULL with 24 adopts nothing in its six searches.
- **E11** (p 0.70). INV with 24: the outside hit rate over every system of the second half is at least 0.05
  above the stored INV value.

The time of each search is reported beside the stored one, since a wider screen is paid for in computing.

If E8 fails, the screen is not the whole cause. If E8 holds and E10 fails, the wider screen buys the right
term at the price of false adoptions, at least on this stream.

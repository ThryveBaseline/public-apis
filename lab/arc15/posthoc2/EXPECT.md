# ARC-15 post-hoc 2: was the largest miss a matter of the dial's grid?

Not registered. Written after the registered results and post-hoc 1 had been read, and committed with
`posthoc2.py` before the script was run on any stream of the registered run. This file is append-only.

## Why

At noise 0.03 with windows spread the tool adopted `x3 cos(2.652 x3)` for the kind whose term is
`sin(3.3 x3)` and never adopted the right term. Post-hoc 1 showed that the lab's first explanation (too little
room in one class) is wrong. What is left is the search itself.

The search weighs a family with a dial on a fixed grid of the dial: the coarse grid first, to keep 12 families,
then a finer grid, on which the families are compared; only the family that wins is tuned between grid points.
For `sin(t x3)` the finer grid has 3.084 and 3.364 on either side of 3.3. The more precise the measurements,
the narrower the range of the dial that fits them. The reading to test: at noise 0.03 that range is narrower
than the grid's step, the nearest grid member loses most of the evidence, and a blunter stand-in whose range
is wider wins the comparison.

## What the script does

It replays the INV arm on the first 100 systems of a stream, to the end of its first search, with the
registered tool unchanged, and checks the record of that search against the stored one. With the tool's own
evidence function, on the same systems, it then gives for `sin(t x3)` and `x3 cos(t x3)`: the place in the
first screen; the evidence of each member of the finer grid; and the evidence on a scan of the dial in steps of
0.01, before anything is adopted and against the classes held when the search ends. Streams: noise 0.03 with
windows spread (the miss), noise 0.03 with a shared window, and noise 0.1 and 0.3 with windows spread (where
the right term was identified).

## What had been seen when this was written

- Every registered output and post-hoc 1.
- The script's output on one rehearsal stream (noise 0.03, windows spread, development seeds, 200 systems),
  to debug it. There the right term was adopted. Both families stood at places 15 and 16 of the first screen.
  On the finer grid the best member of `sin(t x3)` had evidence 69.6 against 122.7 at the top of the scan, and
  the best member of `x3 cos(t x3)` 50.7 against 67.6. The range within 10 of the top was 0.02 wide for
  `sin(t x3)` and 0.08 wide for the stand-in. So the lab has seen, on other seeds, that the right term's range
  is narrow and that the grid loses about half of its evidence.

Nothing of this script on a registered stream had been seen.

## Expectations (p = this lab's prior)

- **R0** (validity). For each stream the replayed first search equals the stored record. A stream where it
  does not is not read further.
- **E4** (p 0.85). Noise 0.03, windows spread, before anything is adopted: the scan of `sin(t x3)` is highest
  within 0.02 of 3.3, and higher there than the scan of `x3 cos(t x3)` anywhere. At full resolution the
  right term wins.
- **E5** (p 0.80). Same stream, on the tool's own finer grid: the best member of `x3 cos(t x3)` has more
  evidence than the best member of `sin(t x3)`. The stand-in wins on the grid.
- **E6** (p 0.65). The range of the dial within 10 of the top of the scan of `sin(t x3)`, before anything is
  adopted, is at most 0.04 wide at noise 0.03 with windows spread, and wider in each of the other three
  streams (a shared window, noise 0.1, noise 0.3).
- **E7** (p 0.70). Noise 0.03, windows spread, against the classes held when the search ends (the stand-in
  among them): the scan of `sin(t x3)` still reaches the threshold somewhere, and no member of the finer grid
  does. The stand-in does not shut the right term out; the grid does.

If E4 fails, the miss is not a matter of resolution: the first 100 systems themselves preferred the stand-in.
If E4 and E5 hold and E7 fails, the grid caused the first adoption and the adopted stand-in then kept the right
term out, which is a second fault. This script changes nothing in the tool, so it can show where the evidence
lies and cannot show that a finer search would have predicted better.

# ARC-15 post-hoc 4: the tool's random generator replayed the stream's in the shared mode

Not registered. Written after every result of ARC-15 had been read, and committed with `posthoc4.py`, `run4.sh`
and `sum4.py` before the script was run on a registered stream. This file is append-only.

## What was found

A review of the next experiment's code by a fresh assistant instance (2026-12-23), which had been given that
code and nothing else, found a coincidence of seeds that ARC-15's registered run shares.

`build15.py` seeds the tool with the stream's seed (`T.Tool(fams, sig, seed=seed, ...)`), and draws a stream
from `default_rng([seed, mode])`, where the mode `shared` has index 0. numpy gives `default_rng(seed)` and
`default_rng([seed, 0])` the same state. The tool uses its generator for two things only: the shuffle of the
shuffled twin in a search (`tool15.py` line 298) and the shuffle of every system's rows in the control arm NULL
(line 270). So in the shared mode those shuffles were not fresh random numbers. They were computed from the
numbers that had placed the stream's training points: after the first few hundred draws, the tool's draws are
the training inputs of the stream, in order, as shares of the window's side.

In the spread mode the stream's generator is `default_rng([seed, 1])`, and the coincidence does not arise.

## Why it could matter, and why the lab thinks it does not

Two registered results lean on those shuffles. H2 (the control adopts nothing) counts 34 stream-modes, 17 of
them in the shared mode. Every adoption by INV had to beat its shuffled twin by the threshold, again in 17
shared-mode streams of 34.

A shuffle is meant to break the tie between a system's inputs and its responses. The permutation applied to a
system's eight rows was the rank order of eight numbers taken from the inputs of other systems of the stream
(the offset between the two sequences means a system is not shuffled by its own inputs at the first search;
later searches were not traced). The inputs of other systems carry no information about this system's noise or
coefficients, so the lab's reasoning says the shuffles did their job. That is reasoning, and the house rule is
that reasoning may acquit only when nothing can be computed. Here the check can be computed: run the same
arms with a generator that is no stream's and compare.

## What the script does

`posthoc4.py` runs one arm (INV or NULL) of the registered tool on one registered stream in the shared mode
with the tool seeded `[seed, 15]`. The seed is an argument of the tool's constructor; no registered file is
changed. It prints the evidence of the coincidence itself, the searches beside the stored run's, and the hit
rates beside the stored ones, scored as the registered analysis scores them. `run4.sh` does this for all 17
streams and both arms; `sum4.py` applies the expectations below.

BASE, GIVEN, BIG and ORC draw no random numbers and are not re-run. BIG's tool has no search.

## What had been seen when this was written

- Every registered output and the three earlier post-hocs.
- The script on one development stream (development seeds, 140 systems, arm INV): of the first 3360 draws of a
  generator seeded as the registered tool was, 3290 were training inputs of the stream; with the tool seeded
  apart, the same three terms were adopted at the same search with the same evidence (79.8, 50.8, 22.3), the
  twins differed (1.6 against -0.7 for the first), and the predictions were equal to the stored ones.

Nothing of this script on a registered stream had been seen.

## Expectations (p = this lab's prior)

- **S1** (the fact). On every stream, the two generators give equal draws, and at least 90% of the first
  14400 draws of the tool's registered generator are training inputs of the stream. p = 0.97.
- **S2** (the control). With its own generator, NULL adopts nothing on all 17 shared-mode streams, and its
  best evidence stays below the threshold 14.7. p = 0.85.
- **S3** (the adoptions). INV adopts the same families at the same searches as in the stored run on at least
  15 of the 17 streams. p = 0.75. A twin decides an adoption only when evidence minus twin is within a few
  units of the threshold; on a stream where that happens the two runs may part and then stay apart.
- **S4** (the predictions). INV's hit rate outside the window, second half, every system: within 0.02 of the
  stored value on at least 15 of the 17 streams, and the mean absolute change over the 17 is at most 0.01.
  p = 0.75.

## What follows from each outcome

- All four hold: the coincidence is recorded as a defect of the registered code with no measured effect, and
  the registered verdicts stand as they are.
- S2 fails: H2 is reported as held on the registered run and not reproduced with independent shuffles, with
  the streams and the evidence of each adoption.
- S3 or S4 fails: the streams that differ are listed with what changed, and each registered hypothesis whose
  count would move with those streams replaced is named. No registered verdict is rewritten; the difference is
  set beside it.

The registered files are not changed in any case. The next experiment seeds its tools apart from its streams.

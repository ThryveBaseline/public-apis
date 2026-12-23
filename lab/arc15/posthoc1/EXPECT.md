# ARC-15 post-hoc 1: can one adopted class hold a stand-in for a term?

Not registered. Written after the registered results had been read, and committed with `posthoc1.py` before the
script was run on the registered predictions. This file is append-only.

## Why

Two things in the registered run point at the same limit of the tool.

1. The largest miss (RESULTS section 3). At noise 0.03 with windows spread the tool adopted `x3 cos(2.652 x3)` for
   the kind whose term is `sin(3.3 x3)`. With the library taken out, the two agree at 0.983 on the box, yet INV's
   outside hit rate on that kind is 0.193 against GIVEN's 0.857.
2. An outside reviewer's remark on `overflow_loss`, which is `max(x1 - x2, 0)`: an adopted class may use at most
   two library features beside its term (`tool15.py`, `classes`). The hinge is half of `|x1 - x2|`, a candidate,
   plus two linear parts. A system with library features of its own has no room left for them.

The lab's reading of both is that a stand-in which equals the true term only after help from the library is
usable in a system with no features of its own and not in one with two. That reading was written into RESULTS as
untested. This is its test, from the stored predictions, with nothing run again.

## What the script does

Part A splits a kind's systems in the second half of a stream by the number of library features the system has
of its own (0, 1 or 2; the generator draws it uniformly) and gives each arm's hit rate inside and outside. The
number is recovered by regenerating the stream from its seed; the script first checks the regenerated stream
against the stored kinds and clean responses.

Part B uses no prediction: for a true term and a stand-in it computes what a constant, the stand-in and at most
two library features leave over on the box without noise, for systems drawn as the generator draws them.

## What had been seen when this was written

- Every registered output, including the hit rates of each kind as a whole.
- Part A on a rehearsal file only (200 systems, development seeds), to debug the script. In that rehearsal the
  miss did not occur: `sin(3.3 x3)` was found in both modes of both streams.
- **Part B in full.** It does not depend on any prediction or seed of the run and was printed while the script
  was debugged. No expectation is stated for it; it is reported as computed.

Nothing of Part A on the registered predictions had been seen.

## Expectations for Part A (p = this lab's prior)

A cell holds about 14 systems, 140 test points outside. The thresholds are wide for that reason.

- **E1** (p 0.60). NOISElo, windows spread, `sin-3.3`: INV's outside hit rate is at least 0.30 for systems with
  no features of their own, at most 0.15 for systems with two, and the first is at least twice the second.
  GIVEN's is at least 0.70 in all three cells.
- **E2** (p 0.80). Control, the same kind where the right term was adopted (NOISElo, shared window): INV's outside
  hit rate is within 0.10 of GIVEN's in all three cells.
- **E3** (p 0.50). `overflow_loss`, windows spread, where the adopted member is `x1 |x1 - x2|`: INV's gain over
  BASE outside is larger for systems with no features of their own than for systems with two. With a shared
  window, where the adopted member is `x1 exp(-2.412 x2/x1)` and Part B shows no dependence on the number of
  features, the two gains differ by less than 0.15.

If E1 fails with INV low in every cell, the reading in RESULTS section 3 is wrong and the miss has another
cause. If E1 holds, the limit is one of what a class can hold, and it is separate from the search: the search
adopted, by its own rule, a hypothesis with strong evidence.

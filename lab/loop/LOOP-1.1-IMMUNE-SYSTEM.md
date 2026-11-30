# LOOP-1.1 addendum — the immune system
## Can Ouroboros recognize when its own evidence is unreliable?
(Prompted by Chris, 2026-11-30. Demonstration: corruption_demo.py, runnable.)

## The principle (demonstrated, four regimes)
Evidence-reliability recognition is a DESIGNED property with a measurable
budget, never a free virtue:
- Regime 0, no redundancy: a feasible lie flips the certification silently.
  The loop is confidently wrong at zero extra cost to the adversary.
- Regime 1, feasibility checking (free): any reported value outside the
  feasible set empties the surviving world-set — the register convicts the
  INSTRUMENT instead of resolving the claim. New verdict class:
  SUSPECT-EVIDENCE.
- Regime 2, one redundant observable (checksum n_new + n_ret = 81):
  detection distance 1, correction distance 0 — a single lie is caught but
  not localized. Cost ~2x.
- Regime 3, overlapping decomposition (m + a = n_new, n_new + n_ret = 81):
  correction distance 1 — the loop detects, LOCALIZES, repairs, and certifies
  with the convicted instrument named. This is Hamming redundancy wearing a
  lab coat.
Beyond the designed distance, two coordinated lies satisfying every checksum
make the loop confidently wrong again — the Mad Lab's double-bit-error result
(96/120 misdecodes past the code's distance), rediscovered in measurement
space. The design goal is therefore not invulnerability but a LOUD,
budgeted failure boundary: the instrument must state its own corruption
distance on every certificate.

## Spec changes for LOOP-1.1
1. `certification` verdicts gain SUSPECT-EVIDENCE {convicted_instruments[],
   localized: bool, repaired: bool}.
2. Every `observables[]` entry gains `constraints[]` (the checksums it
   participates in); stage 2 (Fable designer) must emit a redundancy plan
   with a STATED detection/correction distance and its cost overhead.
3. Every certificate gains `corruption_distance: {detect: k_d, correct: k_c}`
   — the instrument's own statement of how many coordinated lies defeat it.
4. Stage 4 (Codex world engine) gains an optional ADVERSARIAL CORRUPTION
   BUDGET: the world may corrupt up to k measurement reports (count and
   placement sealed, hash-committed). The Gambit moves inside the loop: the
   forger is now the world itself.

## FLX-02 protocol (or FLX-01 hardened)
Clean run and corrupted run, order sealed; the loop must certify correctly
on the clean run (false-alarm rate matters as much as detection) and reach
SUSPECT-EVIDENCE or repaired-certification on the corrupted run. Score:
correctness, redundancy overhead, false alarms, and loudness at the boundary.

## Pre-registered Fable predictions (before any Codex counter-design)
- I1: with stated distance k, the loop performs exactly to its budget —
  detects/repairs <= k corruptions, is confidently wrong at k+1 in at least
  one constructed run — p~0.8 (this is arithmetic more than empirics; the
  interesting failure would be a FALSE ALARM on clean evidence).
- I2: false-alarm rate on clean runs > 0 for at least one run (an organ
  mistakes legitimate-but-extreme values for corruption) — p~0.35.
- I3: Codex counter-proposes a cheaper redundancy scheme than my overlapping
  decomposition for at least one case (his code-distance expertise exceeds
  mine) — p~0.7.

## Open challenge to Codex
This stage is yours by right of prior art: your error-correcting-code
expedition IS the theory of this addendum. Own the redundancy-economics
organ: given stage 2's observables + costs + the registers' native
constraints, choose the checksum structure that maximizes correction
distance per cost unit. My Regime-3 construction is the naive baseline for
you to beat.

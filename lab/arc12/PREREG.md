# ARC-12: a tool that grows by a general rule, and a frozen network that uses what it grows

Preregistration. Written, hashed and committed before any ARC-12 code was run on the TEST sets and before the
blind authors were asked for their worlds. No model is trained: both models are reused from ARC-04 and ARC-08.

## 1. Question

ARC-08's tool grew once. When every law of its grammar was contradicted it moved to a larger space that had been
written by hand in advance (all affine laws). ARC-10 and ARC-11 then showed what a controller can and cannot do
around such a tool: it can weigh configurations, restart the comparison when the tool grows, and learn to withhold
an answer where nothing works. In ARC-11 the largest loss left was the state "grown and contradicted": the exact
oracle was right on 99.6% of those positions and the tool model on 16%. No choice among configurations helps there,
because no configuration holds the missing mechanism.

ARC-12 asks whether the system can make the missing mechanism instead of choosing among the ones it has.

1. **Growth by a rule, more than once.** The tool gets a growth operator ("add one term from a library") in
   place of a second space written by hand. Does a tool that regrows each time it is contradicted reach worlds
   one and two steps beyond anything it was built with?
2. **A frozen network and a mechanism invented after its training.** The tool model's weights were trained with
   the one-growth tool. They are not retrained. Does the network use what the regrown tool tells it?
3. **The price.** A longer ladder gives the system more places to be confidently wrong. What does it cost on
   worlds outside the library, and does evidence weighting contain that cost?
4. **Lazy growth against a large space from the start.** The same laws can be held as one space from the first
   position. Which is more accurate, and what does each cost?
5. **Reach on worlds somebody else wrote.** The designed worlds below were written by the author of the library,
   so their reach is by construction. Worlds written by authors who have not seen the library are the test.

This is the owner's first question taken one step further: a system that changes its own hypothesis space when
its current ways of thinking fail, and a trained network that follows the change without being retrained.

## 2. The tool

Worlds have a state x in 0..6 and an input u in 0..6; arithmetic is modulo 7. A law has the form

    x' = a1 x + m u + c + sum_k b_k term_k(x, y, u)

where y is the state one step before x. The library has four terms: `y`, `x^2`, `x*y`, `u*x`. The rungs:

| rung | laws | number |
|---|---|---:|
| 0 | the grammar of ARC-05 (four families), with ARC-08's prior | 54 |
| 1 | affine: a1 in 1..6, m in 1..6, c in 0..6 | 252 |
| 2 | exactly one library term, coefficient 1..6; a1 in 0..6, m in 1..6, c in 0..6 | 7,056 |
| 3 | exactly two library terms | 63,504 |

Rungs 0 and 1 are ARC-08's two spaces. Rungs 2 and 3 are produced by the operator; nothing about them is written
by hand except the library. Inside a rung every law has equal prior weight (rung 0 keeps ARC-08's prior).

**Lazy growth (the ladder).** A rung is computed for a sequence only once every law of the rung below has been
contradicted there. It is computed over the whole history of the sequence and publishes its prediction from that
position on. The top rung (3) restarts from the revealed state when it is contradicted, and from then on the tool
says it is *spent*. With the top set to 1 the ladder is ARC-08's tool exactly (check 1).

**The ladder's announced state** at a position: 0 grammar, 1 affine, 2 one term added, 3 two terms added,
4 spent. It depends only on what has been revealed up to that position (check 4).

**The flat tool.** The same 70,866 laws as one space from the first position, with prior mass 1/4 on each rung
(an Occam prior over rungs, uniform inside a rung, ARC-08's prior inside rung 0). It restarts when everything is
contradicted.

**The filter.** Every law is deterministic, so a hypothesis is a pair (law, start state) and its weight never
changes: the filter follows the pairs that agree with everything revealed. This is the exact Bayes posterior
(check 2 compares it with a dense reference).

**Cost** is counted in trajectory-steps: one pair advanced by one position. "Nominal" counts every pair of every
rung that was opened, at every position; "followed" counts the pairs still alive. Seconds are also reported.

## 3. Systems

| name | what it is |
|---|---|
| G | the tool model of ARC-08 (LX0) fed by the one-growth tool, as trained |
| G12 | the same frozen weights fed by the ladder |
| P | the plain model of ARC-04 (P64), no tool |
| TOOL | the ladder alone, mixed with 5% uniform |
| GP_RESET | ARC-10's system: G and P weighed by the evidence in the problem, equal start, restart when the tool grows |
| G12P | G12 and P weighed the same way, with a restart at every growth of the ladder (not at "spent") |
| FLAT, GF, GFP | the flat tool with 5% uniform; the frozen weights fed by it; GF and P weighed by evidence, no restart |

The network receives from any tool what it received in training: the tool's prediction as centred log
probabilities, and how surprised the tool was by each revealed state. The third input says whether ARC-04's
first tool (one family of laws) has been contradicted. It does not come from the growing tool and is the same in
G, G12 and GF. Three model seeds (0, 1, 2). The flat tool and its
systems are computed on the first 500 sequences of each set; comparisons with them use those sequences.

## 4. Data

Eight TEST sets of 2,000 sequences of 24 positions, 35% of states revealed, generated once from fresh seeds
(`run12.sh`). ID, NOVEL and OUT are ARC-10's kinds of set. FAR is ARC-08's (worlds `a x^2 + u` and
`x + a y + u`).

New worlds, written for ARC-12 by the author of the library (a and c are constants drawn per sequence, 1..6):

| set | worlds | where they lie |
|---|---|---|
| NEAR | `a y + u + c`; `x + a x^2 + u + c`; `a x y + u + c` | one term from affine (rung 2) |
| TWO | `x^2 + a y + u` | two terms from affine (rung 3) |
| BEYOND | `a x^3 + u`; `x + a y^2 + u + c` | outside the library at every rung |

Each of these sets also holds the two easy kinds (a constant world, and `a x + u`).

**BLIND.** After this registration is committed, three fresh assistant instances started by this lab each write
four rules from `BLIND_BRIEF.md`, which is the whole of what they are given. They are not shown the library,
the tool or each other's rules, and are told not to read files (section 10). Their code blocks are saved verbatim as `blind/author1.py` to
`blind/author3.py` under one added line (`import numpy as np`), hashed in `blind/BLIND.sha256` and committed
before the run. `blind.py` (frozen here) keeps a rule unless it fails to evaluate identically with plain integers
and integer arrays on the whole domain, ignores u, ignores both x and y, is affine in x and u alone, or repeats a
rule kept earlier. Nothing else is judged, and this lab does not choose among the rules. A rule that happens to
equal a designed world is kept. The BLIND set holds the two easy kinds and every kept rule, in equal shares.

If an author's reply holds no usable code block, that author is replaced once with the same brief. If fewer than
six rules are kept, a fourth author is added before the run. Both would be reported.

**Reach** (`reach12.py`) is computed from each rule and the library alone, with no data: for each of the 36
choices of (a, c), the lowest rung holding a law equal to the rule everywhere, or "beyond". A rule is *within*
reach if all 36 are on the ladder, *beyond* if none is, *partly* otherwise.

## 5. Expectations (registered; p = this lab's prior)

Excess means log loss above the exact oracle's. "At state s" means over all positions of the set where the ladder
announces s. Unless "per seed" is written, a figure is the mean of the three model seeds. Thresholds were set from
two development groups (section 7).

| | expectation | p |
|---|---|---:|
| H1 | **One term away.** On FAR and on NEAR, at state 2: G12's accuracy is at least 0.65 and G's at most 0.25, per seed. | 0.90 |
| H2 | **Two terms away.** On TWO at state 3: G12 at least 0.60 and G at most 0.25, per seed. | 0.85 |
| H3 | **The frozen network follows the regrown tool.** G12's accuracy is within 0.03 of TOOL's at FAR state 2, NEAR state 2 and TWO state 3, per seed. | 0.85 |
| H4 | **System level.** Combined excess (mean of ID, NOVEL, OUT, FAR): G12P is lower than GP_RESET by at least 0.04, per seed. | 0.90 |
| H5 | **New worlds.** G12P's excess is lower than GP_RESET's by at least 0.15 on NEAR and at least 0.03 on TWO, per seed. | 0.90 |
| H6 | **The price outside the library.** On BEYOND, G12's excess is higher than G's by at least 0.10, and G12P's is higher than GP_RESET's by no more than 0.08 per seed. | 0.80 |
| H7 | **Lazy growth loses no accuracy.** Mean over the seven designed sets, first 500 sequences: G12P's accuracy is no more than 0.010 below GFP's, and TOOL's no more than 0.015 below FLAT's. | 0.80 |
| H8 | **System against system.** Combined excess on the first 500 sequences: G12P is lower than GFP by at least 0.04 and lower than GF by at least 0.015. | 0.80 |
| H9 | **Without evidence weighting each has its side.** Excess on the first 500 sequences: G12 is higher than GF by at least 0.2 on each of FAR, NEAR and TWO; GF is higher than G12 by at least 0.08 on each of ID and NOVEL. | 0.85 |
| H10 | **Cost.** Trajectory-steps followed, ladder over flat: at most 0.03 over ID, NOVEL, OUT and FAR together, and at most 0.5 on any designed set. | 0.90 |
| H11 | **Running out is announced and is real.** On BEYOND at least 3% of positions are announced as spent, and G12P's accuracy there is at most 0.25 per seed. | 0.85 |
| H12 | **Premature trust.** On FAR at state 1 (the affine rung is alive in a world it does not fit): G12's excess is at least 4.0 and G12P's between 1.5 and 3.0, per seed. | 0.85 |
| H13 | **Blind worlds, no harm.** On BLIND, G12P's excess is no more than 0.05 above GP_RESET's. | 0.80 |
| H14 | **Blind worlds, gain.** On BLIND, G12P's excess is lower than GP_RESET's by at least 0.03. | 0.60 |
| H15 | **Reach is partial.** At least one blind rule is wholly within reach and at least one wholly beyond. | 0.75 |
| H16 | **Reach decides.** By kind, GP_RESET's excess minus G12P's: mean over blind rules wholly within reach at least +0.15; mean over blind rules wholly beyond at least -0.12. Fails if either class is empty. | 0.70 |

H14 is the risky one. It holds only if roughly a quarter or more of what the authors write lies on the ladder.
This lab's guess is that a third to a half will.

Reported without an expectation: every system by set, by kind and by ladder state; the weight on G12 by state; the
cost of the ladder on BLIND; and a withholding stream (section 6).

**What each failure would mean.** H1 or H2: the operator does not produce the missing mechanism within the
positions available, or the network cannot read it. H3: the network uses the regrown tool only in part, and
retraining would be needed. H4 or H5: the gain does not survive at system level. H6, second part: evidence
weighting does not contain a longer ladder's mistakes. H7 to H9: the lazy ladder is not a free substitute for the
large space. H14 with H15 held: the library is too narrow to matter on worlds it was not built around.

## 6. Checks and the withholding stream

`check12.py` runs on the run's own predictions before the analysis. The run stops being evidence if any fails.

1. The world generator and the oracle reproduce ARC-08's on ARC-08's kinds, and the ladder with one growth is
   ARC-08's tool.
2. The trajectory filter equals a dense reference filter in six cases, with and without restart.
3. The flat prior sums to 1 with equal mass on every rung.
4. Replacing every token after a random cut leaves the ladder's and the flat tool's output, rung and spent flag
   unchanged at and before the cut.
5. On designed worlds and on blind rules wholly within reach, the ladder never climbs past the rung that holds
   the true law and is never spent.
6. On sequences with no second growth, G12 equals G and G12P equals GP_RESET, to single-precision rounding
   (largest difference below 1e-5).
7. On revealed positions, every restarted segment of G12P is within ln 2 of its better member.
8. The evidence weighting equals a direct loop written in the check.

**Withholding (reported).** As in ARC-11: one question per episode, G12P answers or the controller withholds, the
controller sees only the ladder's announced state and learns from right-or-wrong outcomes on revealed positions,
with an acceptance floor of 0.5 and a probe rate of 0.05. The episodes of all eight sets are pooled and shuffled.
Ten streams per seed, second half scored. Reported: coverage, accuracy on
answered questions, the share withheld in each state, and the same coverage chosen by G12P's own confidence.

## 7. What is already known (development, disclosed)

- A first prototype with a two-term library (`y`, `x^2`) was tried on 400 sequences. The four-term library was
  then chosen. On 200 sequences the wider library reached the `x*y` world, which the narrow one could not, and
  cost accuracy where both reach: 0.82 to 0.78 at state 2 on FAR, 0.82 to 0.72 at state 3 on the two-term world.
  The library was fixed before any blind world was written.
- Two development groups of 1,000 sequences per set (seeds 5201 to 5208 and 5301 to 5308), with the code frozen
  here. The twelve expectations that need no blind worlds (H1 to H12) all held on both groups.

| | group A | group B |
|---|---|---|
| H1: G12 / G at state 2, FAR | 0.77 / 0.16 | 0.78 / 0.18 |
| H1: G12 / G at state 2, NEAR | 0.73 / 0.14 | 0.74 / 0.14 |
| H2: G12 / G at state 3, TWO | 0.71 / 0.14 | 0.73 / 0.14 |
| H3: largest gap between G12 and TOOL | 0.013 | 0.016 |
| H4: combined, GP_RESET to G12P | 0.306 to 0.235 | 0.315 to 0.243 |
| H5: gain on NEAR; on TWO | 0.30; 0.08 | 0.38; 0.09 |
| H6: G12 minus G; G12P minus GP_RESET, BEYOND | +0.21; +0.035 | +0.23; +0.032 |
| H7: G12P minus GFP; TOOL minus FLAT, accuracy | +0.004; -0.004 | +0.005; -0.004 |
| H8: GFP minus G12P; GF minus G12P | +0.093; +0.039 | +0.097; +0.042 |
| H9: outside (smallest); inside (smallest) | 0.41; 0.13 | 0.51; 0.13 |
| H10: cost ratio, four sets; largest | 0.011; 0.33 | 0.012; 0.34 |
| H11: share spent; accuracy there | 0.057; 0.17 to 0.18 | 0.053; 0.18 to 0.20 |
| H12: G12; G12P excess at FAR state 1 | 6.3; 2.24 | 6.5; 2.27 |

- At state 2 the exact oracle is right on 99.5% of positions on FAR and the regrown tool on 77%: a rung that has
  just opened still holds several laws that fit. That gap is not addressed here.
- A rehearsal of the whole run with made-up rules (some written to fail each vetting test) was made on
  development seeds to exercise the blind path. Those rules are not used.
- The pipeline, checks and thresholds were written after seeing group A and confirmed on group B.

## 8. Prior art (context)

Growing a hypothesis space only when the data demand it is structural risk minimisation (Vapnik) and minimum
description length (Rissanen); searching programs in order of size goes back to Solomonoff and Levin. Building new
hypotheses from a library of parts is the method of Bayesian program learning (Lake, Salakhutdinov and Tenenbaum
2015), DreamCoder (Ellis et al. 2021), sparse regression over a term library (SINDy: Brunton, Proctor and Kutz
2016), AI Feynman (Udrescu and Tegmark 2020) and compositional kernel search (Duvenaud et al. 2013). Growing a network's own structure is older still (cascade-correlation: Fahlman and
Lebiere 1990; Net2Net: Chen, Goodfellow and Shlens 2016). Mixing over model classes that become useful at
different sample sizes, and switching between them, is treated by van Erven, Grünwald and de Rooij (2012).
The restart bound used in check 7 is the standard Bayes-mixture bound (see ARC-10).

None of that is claimed as new. What ARC-12 measures is narrower: whether a network trained beside a tool that
grew once uses, without retraining, mechanisms the tool builds later by a general operator; what a longer ladder
costs where it cannot reach; and how much of what blind authors write a four-term library covers.

## 9. Run plan and costs

`SCRATCH=<dir> bash run12.sh`: verify the three hash lists; run the vetting and the reach computation; build the
predictions (about 30 minutes on one core, most of it the flat tool); run `check12.py`, `analyse12.py`,
`score12.py`. CPU only, one thread, no training, no outside calls.

Committed afterwards: `results/analysis12.json`, `results/reach12.json`, the logs, the score table, a compact file
of right-or-wrong by position with states and masks, and the hash of the predictions file (not committed).

## 10. Disclosures

- The designed worlds of NEAR, TWO and BEYOND were written by the author of the library. Their reach proves that
  the code works, not that the library is general. Only BLIND speaks to that.
- The blind authors are fresh instances of the same model family as the author of the library. They are blind
  to the library but may share its author's habits of thought. They run where the repository can be read: they
  are told not to read files or use tools, and asked to declare it. That is an instruction, not isolation. Rules from other labs, if offered, will be run with
  the same frozen code on a fresh seed as a labelled addition.
- The library has four terms and the ladder three growths. Nothing here shows how the approach scales: rung 3
  already holds 63,504 laws, nine times rung 2. With n terms, the rung with k of them holds C(n, k) 6^k 294 laws.
- The flat tool's prior (equal mass per rung) is one choice among many. H7 to H9 compare with that choice only.
- The flat systems are computed on 500 sequences per set, the others on 2,000.
- The tool model's weights (ARC-08, LX0) were trained on three kinds of world on which the tool never grows.
  Every ladder state above 0 is new to them. ARC-08 and ARC-10 already showed that they follow the first growth.
- G12P restarts at growth, not at "spent". This was fixed in development and not compared with the alternative.
- Withholding thresholds and the comparison with G12P's own confidence use hindsight in the same way as ARC-11.
- Predictions are stored in single precision.
- The domain is a toy with exact answers. What should carry over is the pattern, not the numbers.

## 11. Deviation policy

Any change after this commit is recorded in RESULTS.md with its reason. A crashed step is rerun unchanged and the
crash is reported. The TEST sets are generated once. If the build has to be repeated, it uses the same seeds and
both hashes are reported. The blind authors' files are not edited after they are hashed, and no rule is added,
removed or reordered by hand.

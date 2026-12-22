# ARC-10 review 1: expectations, written before the script was run

This is post-hoc work. It was written after ARC-10's results (4af8d14f) and after an outside review of that commit
made three points:

1. check10's causality test holds the predictions, the observation mask and the events fixed. It tests the
   weighting function, not the pipeline that produces its inputs.
2. The loss bounds apply to revealed positions only. The evaluation reports loss on all positions. Each restart
   restarts the comparison for both members, and each restarted segment has its own allowance.
3. The recorded seconds time only the networks' forward passes. They leave out the tools and the weighting.

`review1.py` answers each with a computed check on ARC-10's TEST sets and reused models (seed 0). It changes no
frozen file. Nothing here alters a registered verdict.

## A. End-to-end prefix test

For every sequence a cut position is drawn. Everything a system could not have seen when it predicted that
position is then replaced: the hidden states from the cut on, the observation mask from the cut on, and the inputs
after the cut. The whole pipeline is recomputed from the tokens: both tools, their records and events, every
member's forward pass, every weighting rule and every mixture. Two replacements are used: random, and one in which
every later state is revealed.

A leaky rule is included as a control: full averaging that also counts the current position's outcome.

| | Expectation | Confidence |
|---|---|---|
| A1 | For every set, rule and replacement, no member prediction, weight or mixture at or before the cut changes by more than 1e-6, and no event at or before the cut changes at all. | 0.9 |
| A2 | The leaky control changes by more than 1e-3 at or before the cut on every set. | 0.97 |

If A1 fails, ARC-10 has a leak and its results are in question until it is found.

## B. Scope of the bounds

| | Expectation | Confidence |
|---|---|---|
| B1 | The reviewer's witness, executed: two opposite predictors, two positions, nothing revealed. Full averaging stays at one half, and its loss over all positions exceeds the better predictor's by 2 ln 2, more than ln 2. | 0.99 |
| B2 | On TEST, on revealed positions, GP_FULL's loss exceeds the better member's by at most ln 2 on every sequence, and GP_RESET's by at most ln 2 on every restarted segment. | 0.97 |
| B3 | On all positions, GP_RESET's loss exceeds the better member's by more than ln 2 on at least 5% of sequences. The bound does not carry over to the metric the evaluation reports. | 0.8 |
| B4 | Clearing only G's record at growth, in place of restarting the comparison, is a different rule. It puts at least 0.95 of the weight on G after growth, scores below GP_RESET on OUT_after_grown, and scores at least 0.5 nats worse on FIB_after. | 0.8 |

## C. Whole cost

Each part is timed on the five TEST sets: the LAZY tool with its record, the repairing tool with its record, each
network's forward pass, and each rule's weighting and mixing.

| | Expectation | Confidence |
|---|---|---|
| C1 | GP_RESET end to end (LAZY tool, two forward passes, weighting and mixing) takes at most half of P256's forward pass. The claim in RESULTS §4 survives the full count. | 0.7 |
| C2 | The tool and the weighting together add at most 15% to GP_RESET's two forward passes. | 0.6 |

Also recorded, with no expectation: the position at which sequences grow, and the size of the replay a streaming
system would have to run at that position (the larger family over the whole retained history).

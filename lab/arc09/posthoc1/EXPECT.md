# ARC-09 post-hoc check 1: are the two configurations complementary in competence?

Post hoc, 2026-12-22. Written and committed before `posthoc1.py` was run. No model is trained. The sets are
ARC-09's own TEST sets, which are spent.

## Why

ARC-09's results say that "complementary errors come from architecture, not seed", and answer the owner's second
question with "yes for tool against plain". Both statements rest on log loss alone. ARC-09 never measured whether
one configuration is *right* where the other is wrong.

ARC-11 measured it for a different pair (a tool-equipped network and a separate plain network) and found that the
plain one is at chance where the other is wrong. This check asks the same of ARC-09's own pair: the tool
configuration and the plain configuration of one set of weights (arm S, seeds 0 to 2).

## What is computed

At positions 3 to 23 of ARC-09's five sets:

- accuracy (most probable state = true state) of the plain configuration, the tool configuration, their
  evidence-weighted mixture (ARC-09's LAZY2) and the exact oracle;
- how often the plain configuration is right at the positions where the tool configuration is wrong, and the
  reverse. A blind guess among seven states is right 14.3% of the time.

## Expectations (p = this lab's prior)

| | Expectation | p |
|---|---|---|
| E1 | Where the tool configuration is wrong, the plain configuration is right at most 17% of the time, on every seed | 0.75 |
| E2 | The mixture's accuracy is within 0.01 of the tool configuration's, on every seed | 0.75 |
| E3 | The mixture's combined excess log loss is at least 0.15 below the tool configuration's, on every seed (this restates ARC-09's result, as a check on the script) | 0.95 |

If E1 and E2 hold, ARC-09's wording is corrected in its results file: the two configurations are complementary in
calibration, not in competence. If E1 fails, the wording stands for this pair and ARC-11's finding is narrower
than it looks.

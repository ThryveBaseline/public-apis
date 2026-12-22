# ARC-09 post-hoc check 1: results

Post hoc. Expectations and script were committed (6da21a96) before the script was run. Sets: ARC-09's own TEST
sets, which were spent. Run once; no deviation.

| | Expectation | Seed 0 | Seed 1 | Seed 2 | Verdict |
|---|---|---|---|---|---|
| E1 | Where the tool configuration is wrong, the plain one is right at most 17% of the time | 13.0% | 11.3% | 12.3% | held |
| E2 | The mixture's accuracy is within 0.01 of the tool configuration's | +0.0004 | +0.0002 | +0.0000 | held |
| E3 | The mixture's combined excess log loss is at least 0.15 lower | 0.260 | 0.272 | 0.270 | held |

| Accuracy, positions 3 to 23, mean of three seeds | Plain | Tool | Mixture (LAZY2) | Either right | Exact oracle |
|---|---|---|---|---|---|
| | 0.396 | 0.682 | 0.682 | 0.721 | 0.858 |

Where the tool configuration is wrong, the plain configuration of the same weights is right 12.2% of the time on
average. A blind guess among seven states is right 14.3%. The plain configuration is slightly *worse* than a blind
guess there, on every seed. The oracle is right on 64% of those positions.

The mixture gains 0.27 in log loss and nothing in accuracy. ARC-09's two configurations are complementary in
calibration and not in competence, as ARC-11 found for a tool-equipped network and a separate plain one.

"Either right" (0.721) is the accuracy of a selector that always knew which configuration to believe. It is 3.9
points above the tool configuration. A blind guess at the positions where the tool is wrong would collect 4.5
points by the same count. The headroom that "either right" seems to show is no more than luck would give.

Figures: `results/posthoc1.json`. Log: `results/posthoc1_log.txt`.

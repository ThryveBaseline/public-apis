# ARC-11 results: what a configuration controller can add, and what it cannot

Registered in `PREREG.md` (commit 92b653f1) before any run on the TEST sets. Run once with `run11.sh`; all hashes
verified; 28 controller checks and 14 run checks passed. No deviation from the registration.

**All twelve expectations held.** The thresholds came from two development groups, so this is a replication on
fresh sets, not a discovery on them. The registration put the chance of all twelve at about 0.4.

## 1. Verdicts

| | Expectation | Result | Verdict |
|---|---|---|---|
| H1 | Memory helps a little with two configurations (below 0, above −0.015, every seed) | −0.0064, −0.0065, −0.0064 | held |
| H2 | Memory moves cost: OUT_after_grown ≤ −0.04, FAR ≥ +0.005 | −0.083, +0.018 | held |
| H3 | Memory helps more with four (≥ 0.006 every seed, more than with two) | 0.0126, 0.0128, 0.0126 | held |
| H4 | Where G is wrong, P is right ≤ 16.7% in every state and ≤ 15.0% overall | 13.0% to 14.5%; 13.7% | held |
| H5 | Mixture accuracy within 0.005 of G's; log loss ≥ 0.15 lower | +0.0004, +0.0006, +0.0001; 0.211, 0.217, 0.222 | held |
| H6 | Learned choice within 0.005 of always G; the announced state adds ≥ 0.002 | −0.0004 ±0.0005; +0.0058 ±0.0006 | held |
| H7 | Withholds ≥ 85% of state 5, ≤ 2% elsewhere; ≥ −0.003 against G's own confidence | 93.0%, 0.0%; +0.0015 ±0.0010 | held |
| H8 | Acceptance at 0.8: state with confidence band ≥ −0.015; state alone ≤ −0.05 | −0.0053 ±0.0005; −0.0806 ±0.0011 | held |
| H9 | Tool lost: hedge and restart beat carry by ≥ 0.03; hedge ≥ restart − 0.010 | +0.0855 ±0.0156, +0.0852 ±0.0161; +0.0003 ±0.0039 | held |
| H10 | Equivalent model: hedge ≥ carry − 0.010; restart ≤ carry − 0.005 | −0.0037 ±0.0027; −0.0159 ±0.0029 | held |
| H11 | G where P agrees is ≥ 0.05 below G by its own confidence at the same coverage | −0.0829 ±0.0016 | held |
| H12 | Four configurations with memory beat ARC-10's best system by ≥ 0.010, every seed | 0.0176, 0.0186, 0.0179 | held |

The full tables are in `results/score11.txt`. Every number below is from it.

## 2. A second configuration adds calibration, not competence

This is the result that changes how the earlier experiments should be read.

| Accuracy, positions 3 to 23 | G | P | GP mixture | Exact oracle |
|---|---|---|---|---|
| All sets | 0.756 | 0.392 | 0.756 | 0.856 |

Averaging G with P lowers the excess log loss from 0.520 to 0.303. It does not make the system right more often:
the mixture's accuracy differs from G's by less than 0.001 on every seed.

The reason is in the positions where G is wrong. There, P is right 13.7% of the time. A blind guess among seven
states is right 14.3%. P knows nothing that G does not. What P contributes is doubt: where G is confidently wrong,
the mixture is less confident. Log loss rewards that and accuracy does not.

ARC-09's results said that a tool configuration and a plain configuration have complementary errors, on log loss
alone. For the pair tested here that is true of their log loss and false of their competence: **the plain model
calibrates the tool-equipped one; it does not correct it.** ARC-09's own pair (two configurations of one set of
weights) is checked separately in `../arc09/posthoc1/`.

Where the oracle is right and G is wrong (51.7% of G's errors), the missing knowledge is in no configuration. By
announced state the oracle is right on 23%, 47%, 51%, 72%, 91% and 99.6% of G's errors. The last figure is state
5: the tool has grown, and the grown family has been contradicted too. G is right there 16% of the time and the
oracle 99.6%. A better controller cannot recover that. A tool that grows again might.

The 16-times-larger plain model (B) is right 38.9% of the time. The small plain model is right 39.2%.

## 3. Memory across problems

| Combined excess log loss | Equal start | With memory |
|---|---|---|
| G, P | 0.303 | 0.297 |
| G, S, P, T | 0.298 | 0.285 |

Memory matters in proportion to how much there is to choose between. With two configurations the evidence inside
one problem settles the choice quickly, and a learned prior saves 0.006. With four it saves 0.013.

Memory also moves cost. The learned prior on G is 0.59 at the start of a problem, 0.76 at growth, and 0.17 where
the grown family has already been contradicted. After growth in the affine outside worlds this is a large gain
(0.242 to 0.158). In the far worlds it is a loss (0.741 to 0.759): the tool has just grown, memory says to trust
it, and there the grown tool is wrong.

The four-configuration pool contains S, which met one of the two far worlds in training (disclosed in the
registration). Its FAR figures are not a test on unseen worlds.

## 4. When only one configuration may answer

**Learned choice adds almost nothing here.** Over the stream it is within 0.0004 of always using G. The ceiling
explains it: the best configuration for each announced state, chosen with hindsight, scores 0.766 against 0.755
for G. In the second half of the stream the learned choice reaches 0.760. The announced state is worth 0.006
over a controller that does not see it.

The learned choice uses G on 48% of questions, T on 42% and P on 10%. By the cost constants measured in ARC-10's
review, that is about 59% of the cost of running G and P on everything (arithmetic from those constants, not a
new timing).

**Learned withholding works.** With a floor of 0.5, the controller learned from right-or-wrong outcomes alone to
withhold 93% of state-5 questions and none elsewhere.

| Second half of the stream | Answered | Accuracy on answered |
|---|---|---|
| G, always | 100% | 0.756 |
| Controller with a floor of 0.5 | 95.2% | 0.789 |
| G by its own confidence, same coverage (hindsight threshold) | 95.2% | 0.788 |
| G where P agrees | 40.8% | 0.881 |
| G by its own confidence at that coverage | 40.8% | 0.964 |
| 16× plain model by its own confidence | 95.2% | 0.402 |

On the questions it withheld, G would have been right 16% of the time. The controller matches G's own confidence
without reading it, from a six-valued state and outcome counts.

**Agreement with a weak second model is a poor signal.** Requiring P to agree keeps 41% of the questions at 0.881.
G's own confidence keeps the same number at 0.964.

**Acceptance after the run.** A controller that sees the tool's state and G's confidence band, with a floor of
0.8, answers 71.8% of questions at 0.942. That is 0.005 below a threshold on G's confidence chosen with hindsight.
The tool's state alone is 0.081 below.

## 5. When a configuration is replaced and the controller is told

| Accuracy over the next 250 questions | Carry the record | Start again | Hold both |
|---|---|---|---|
| G loses its tool | 0.557 | 0.642 | 0.643 |
| G is replaced by an equivalent model | 0.757 | 0.741 | 0.753 |

Each fixed policy is right in one case and costly in the other: carrying costs 8.5 points when the change is
harmful, and starting again costs 1.6 points when it is harmless. Holding both, with one question for the whole
configuration, is within 0.0003 of the better policy in the first case and 0.004 in the second.

In full-information mode a declared change matters less. Replacing G by an equivalent model moved the log loss by
0.0002 whatever the policy. Replacing it by the repairing-tool model cost 0.016 if the old memory was carried.

## 6. What this says about the owner's questions

1. *Can a system reconfigure itself by problem?* Yes, and the part that pays is the one that says where the
   system's ways of thinking have run out. Choosing between working configurations was worth 0.4 points.
   Knowing where none works was worth 3.3 points of accuracy on answered questions.
2. *Do different configurations of one model give complementary intelligence?* Here, no. They give calibration.
   Complementarity has to be measured as "right where the other is wrong", and on that measure the second
   configuration is at chance.
3. *Small with structure against large without?* Unchanged from ARC-10 and restated in accuracy: 0.756 against
   0.389.

## 7. Limits

- A toy with exact answers, 24 positions, seven states. The numbers will not carry to a language model. The
  contract and the pattern of results might.
- Thresholds were set on development groups. Twelve of twelve is a replication.
- One question per episode in part C. Nothing here tests a controller within one long problem.
- "G loses its tool" was simulated by letting P answer in G's place.
- The confidence comparison uses a hindsight threshold, which favours the comparison and not the controller.
- The tool's state is computed for every question, whichever configuration answers.
- Other work ran on the same machine during the run. No result depends on timing.

## 8. Files

`results/analysis11.json` (all figures), `results/score11.txt` (tables and verdicts), `results/positions11.npz`
(whether each configuration was right at every position, with states and masks), the four logs, and
`results/test11.sha256` (hash of the 112 MB predictions file, not committed).

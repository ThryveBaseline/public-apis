# ARC-10 review 1: results

Post-hoc. An outside review of ARC-10's results (4af8d14f) reproduced every score from the saved data and made
three points about what the results do and do not establish. `EXPECT.md` and `review1.py` were committed (74014b4c)
before the script was run. It uses ARC-10's TEST sets and the reused models of seed 0. No frozen file was changed,
and no registered verdict changes.

All eight expectations held.

| | Expectation | Result |
|---|---|---|
| A1 | Nothing at or before the cut changes when everything after it is replaced | **held**: members and events change by exactly 0; weights and mixtures by at most 2.3e-15 |
| A2 | The leaky control is caught | **held**: its weights change by 0.99, its mixture by 0.85–0.91 |
| B1 | The reviewer's witness exceeds ln 2 on all positions | **held**: 1.386 (2 ln 2) with no revealed position |
| B2 | Revealed-position bounds hold on TEST | **held**: largest excess 0.6931 on every set, for full averaging and for every restarted segment |
| B3 | The bound does not carry to all positions | **held**: GP_RESET exceeds the better member by more than ln 2 on 54% of sequences |
| B4 | Clearing one member's record is a different rule | **held**: weight on G 0.9996; OUT_after_grown 0.103 against 0.248; FIB_after 2.772 against 1.948 |
| C1 | GP_RESET end to end takes at most half of P256's forward pass | **held**: 65.7 s against 155.8 s (0.42) |
| C2 | Tool and weighting add at most 15% to the two forward passes | **held**: 11.6% |

## A. The pipeline is causal, end to end

check10 tested the weighting function with its inputs held fixed. That left the tools, the events and the
networks untested. Here, for each of the 2,000 sequences of each set, a cut was drawn between positions 1 and 22.
The hidden states from the cut on, the observation mask from the cut on and the inputs after the cut were
replaced, once at random and once with every later state revealed. At least 99.6% of sequences had different
tokens after the cut. Everything was then rebuilt from the tokens: both tools, their records and events, four
networks' forward passes, six weighting rules and seven mixtures.

- **Tools, records and events:** no difference at or before the cut.
- **Networks:** no difference at or before the cut (exactly 0).
- **Weights and mixtures:** at most 2.3e-15, which is rounding in the running sum.
- **Control:** a rule that also counts the current position's outcome changed its weights by 0.99.

The growing tool computes its larger family only for sequences that grow at some point, which is a choice made
with knowledge of the whole sequence. The test shows that this choice affects cost only: no value at or before
the cut depends on it.

## B. What the bounds cover

**The witness.** Two predictors that each put all their mass on a different symbol, two positions, nothing
revealed. Full averaging stays at one half each. Its loss over both positions is 1.386 (2 ln 2); the better
predictor's is 0. The guarantee is untouched, because it speaks only of revealed positions and there are none.

**On TEST, revealed positions.** The largest excess of GP_FULL over the better member, per sequence, is 0.6931 on
every set. The largest excess of GP_RESET on any restarted segment is 0.6931 on every set. Both equal ln 2 to nine
decimal places: the bound is met and is tight.

**On TEST, all positions.** This is what the evaluation reports, and no bound covers it.

| Set | Share of sequences where GP_RESET exceeds the better member by more than ln 2 | Mean excess over the better member, nats per sequence |
|---|---|---|
| ID | 64% | +1.30 |
| NOVEL | 74% | +1.48 |
| OUT | 27% | −2.98 |
| TRI | 34% | −1.70 |
| FAR | 69% | +2.14 |

Inside the grammar the mixture pays more than ln 2 on most sequences. That is the cost of the equal prior, paid
at unrevealed positions, where no evidence arrives. Outside the grammar the mixture beats the better member on
average, because it can switch within a sequence.

**Restarting a comparison is not clearing a record.** ARC-10's rule restarts the comparison for both members. A
sequence that grows has two segments, and each has its own ln 2 allowance. In OUT, 48% of sequences grow, so the
mean allowance is 1.48 ln 2. Clearing only G's record while P keeps its own is a different rule, measured here as
GP_CLEARG:

| Seed 0 | Weight on G after growth (OUT) | OUT_after_grown | FIB_after | SQR_after | Combined |
|---|---|---|---|---|---|
| GP_RESET | 0.84 | 0.248 | 1.948 | 2.008 | 0.299 |
| GP_CLEARG | 0.9996 | 0.103 | 2.772 | 2.828 | 0.355 |

P's record is a sum of negative numbers, so a member whose record is cleared outranks it at once. Where the
grown tool is right this is ideal; where it is wrong (SQR, FIB) nothing holds it back. With more than two members,
the rule that leaves the unchanged members' standing alone and gives the changed member a fresh one is the
specialists rule (GP_SPEC), not this.

## C. The whole cost

Seconds over the five TEST sets, one process, one thread:

| Part | Seconds |
|---|---|
| Growing tool with its record | 6.8 |
| Repairing tool with its record | 2.7 |
| Forward pass, LX0 | 31.3 |
| Forward pass, P64 | 27.5 |
| Forward pass, TX | 31.0 |
| Forward pass, P256 | 155.8 |
| Weighting and mixing, any rule | 0.03 |

End to end, GP_RESET takes 65.7 s (tool, two passes, weighting) against 155.8 s for P256: a ratio of 0.42. The
claim in RESULTS §4, "under half of P256's evaluation time", was made from forward passes alone (a ratio of 0.37
on the run's own figures). It survives the full count, with a smaller margin. These seconds are 8–17% higher than
the run's, on a different day; the ratio is the comparable figure.

**The replay a streaming system would run.** The growing tool, as built, computes the larger family over the
whole sequence. A system that reads one position at a time has to keep the history and replay it when the tool
grows.

- Growth comes at position 10.8 on average (latest: 23), in 48% of OUT and FAR sequences and 33% of TRI.
- Before growth the tool does 378 hypothesis-steps a position. After it, 1,764.
- At the growth position the replay is 20,750 hypothesis-steps on average (42,336 at most), about 55 positions'
  worth of pre-growth work at once.
- The history to keep is one input and one revealed state per position.

ARC-08's count of hypothesis-steps already charged the larger family for all 24 positions of every sequence that
grows, so the total was counted. What it did not show is that the charge arrives in one step.

## Deviation

The first start of the script was stopped by the harness's 10-minute task limit, after four of five sets and
before any output was written. It was started again unchanged. The log of the completed run is in `results/`.

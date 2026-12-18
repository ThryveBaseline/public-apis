# ARC-02 — Is the loop's gain cross-time feedback or extra depth?

Registered 2026-12-18, before any ARC-02 model was trained and before ARC-01's Addendum C was evaluated.
Append-only after commit. Lane: Architectural Intelligence, applications within ORGANON. Synthetic only, numpy, lowest
CPU priority, no GPU, no provider calls, no protected or custody material.

## 1. Why

In ARC-01 (E3), a 64x4 transformer trained with the loop 3->1 (R4: layer 1 at token t reads
`beta*h_1(t) + alpha*h_3(t-1)`) has 19% less test-ID excess NLL than the same model without it (P4), and also beats a
4.4x larger plain model (P8w). Block FLOPs per token are the same for R4 and P4. Mean test-ID excess NLL over three
seeds: P4 1.3133, R4 1.0642, so the gain G = 0.2491 nats. By gap since the last revealed state, R4's gain sits at gaps
1-2 (1.358 -> 1.006) and 3-4 (1.725 -> 1.460); gaps 5-8 barely move (1.690 -> 1.670) and gaps 9+ not at all.

The loop changes two things at once:

1. **Cross-time channel.** Deep state from token t-1 reaches a shallow layer at token t without going through
   attention. This makes the stack recurrent: one application of the learned update per token.
2. **Extra effective depth.** Layers 1-2 at token t see input that already passed through layers 1-3 once (at t-1).

ARC-02 separates them, and asks two "where" questions: how much of the stack should sit inside the loop, and how much
the trained model actually uses the channel.

Prior art that bears on it: Feedback Transformer (Fan et al. 2020, top-layer memory fed to all layers at later steps);
looped and universal transformers (Dehghani et al. 2019; Giannou et al. 2023) give extra depth on the same token;
Merrill, Petty and Sabharwal (2024) argue that state tracking of non-solvable group products is out of reach of
fixed-depth transformers and in reach of recurrence. HAW's hidden update is an affine map on Z_7: the group is
non-commuting but solvable, so that theory does not rule fixed depth out here; it only makes recurrence the more
natural fit. My reading is that the channel, not depth, carries the gain. That is the hypothesis under test, not a
result.

## 2. Arms (all 64x4, same code path, same data stream and schedule as ARC-01 E3, 4000 steps, seeds 0, 1, 2)

| arm | what it is | block passes per token | new |
|---|---|---|---|
| P4 | plain (ARC-01 models, re-evaluated) | 4 | no |
| R4 | cross-token loop 3->1 (ARC-01 models, re-evaluated) | 4 | no |
| S4 | same-token loop 3->1: layers 1-2 run, then run again on `beta*h_1 + alpha*h_3` of the same token | 6 | yes |
| R40 | cross-token loop 4->0: the whole stack inside the loop | 4 | yes |
| R21 | cross-token loop 2->1: one block inside the loop | 4 | yes |

S4 gets 1.5x the block compute of R4 and still no cross-time channel. That favours S4, on purpose. alpha and beta are
learned per-dimension vectors (init 0.2 and 1.0) in every loop arm, as in ARC-01.

Evaluation-time ablations (no training):

- `R*|rec_cut`: the trained cross-token loop with alpha set to 0 (beta kept).
- `R*|rec_shuffled`: the channel fed with h_s(t-1) from another sequence of the batch (rows rolled by one).
- `S4|same@K`: the trained same-token loop run K = 0, 2 or 3 times instead of once.

Code: `model2.py` (variants; imports ARC-01's `model.py` unchanged), `train2.py` (ARC-01's `train.py` plus the kind
`same`), `eval2.py` (imports ARC-01's `evalarc.py` for data and metrics, unchanged). Checks done before registration on
200-step smoke models (not part of any result): `train2.py rec` reproduces ARC-01's `train.py` exactly (same loss to
4 decimals); `eval2.py` reproduces `eval_long.py` exactly on the same model; `same@1` equals `same` and `same@0` equals
the plain path to 0.0 maximum difference.

## 3. Measures

Primary: mean test-ID excess NLL over the three seeds (excess over the exact Bayes filter). Also reported: LONG and
SPARSE test sets, gap profiles, pass@k, training wall time (contended machine; not a clean cost measure).
Recovered fraction of the loop's gain: f(X) = (P4 - X) / (P4 - R4), on mean test-ID excess, with P4 and R4 as
re-evaluated by `eval2.py` (they must equal E3's numbers; any difference is reported and these re-evaluated values used).

## 4. Expectations (my priors), written before training

- F1. The same-token loop recovers less than half of the gain: f(S4) < 0.5 (p = 0.75).
- F1b. It recovers less than a fifth: f(S4) < 0.2 (p = 0.55). For scale, P8w at 4.4x parameters has f = 0.07.
- F2. The trained R4 depends on its channel: with alpha = 0, test-ID excess is above P4's mean for every R4 seed
  (p = 0.8).
- F2b. A channel from the wrong sequence is worse than no channel: mean test-ID excess of `rec_shuffled` above
  `rec_cut` over the R4 seeds (p = 0.6).
- F3a. Putting the whole stack in the loop is at least about as good: f(R40) >= 0.9 (p = 0.5).
- F3b. A one-block loop recovers at least half: f(R21) >= 0.5 (p = 0.5).
- F4. A deeper loop reaches further back: R40's mean excess at gaps 5-8 is lower than R4's by at least 0.02
  (p = 0.4).
- X1 (test-time depth). Running S4's loop more often at test time does not help: `same@2` not lower than `same` on
  test-ID by more than 0.005 (p = 0.7).

Reading rules: F1 failing with F2 holding would mean depth alone can reproduce the gain but the trained loop model still
uses the channel; F1 holding with F2 holding is the cross-time-channel reading. If F2 fails (cutting the channel barely
hurts), the trained R4 does not rely on it and its gain needs another explanation (for example, better optimisation).

## 5. Limits stated in advance

One synthetic task (HAW), tiny models, 4000 steps. ARC-01's Addendum C (10000 steps, seed 0) may show that E3 measures
learning speed; ARC-02 is then a statement about the 4000-step regime, and says so. Three seeds per arm. The wall time
is contended and serial-per-token for the cross-token arms, which also loses training parallelism over the sequence:
a cost that FLOP counts hide.

## 6. Run order

`run2.sh` trains seed 0 of S4, R40, R21, then seed 1, then seed 2 (two at a time, nice 19), then evaluates all new
models and ARC-01's P4 and R4 seeds with `eval2.py`. Scoring of F1-X1 is by `score2.py`, written before the
evaluation output exists.

## Addendum A (2026-12-18, exploratory; registered after training started and before any ARC-02 evaluation output existed)

**Question.** The owner asked whether different architectural configurations of the same model can be complementary.
ARC-01 E4 answered no for configurations of one set of weights without training (their errors correlated at phi 0.93).
Here the loop placements are trained separately, so the question is whether placement makes errors more diverse than
a change of seed does. `explore_mix.py` computes, on test-ID only:

- for each arm, the mean pairwise phi of the avoidable-error indicators of its three seeds, and the excess of the
  three-seed mixture (average of predictive distributions);
- for the three loop placements (R4, R40, R21), three mixtures that each use every placement once and every seed once
  (rotations), so that placements are never compared at a shared seed (a shared seed means shared initial weights and
  the same data order); their mean pairwise phi and mean excess.

**Expectations (my priors).**

- M1. Errors differ more across placements than across seeds: mean placement phi below the mean within-placement seed
  phi of the three loop arms (p = 0.45).
- M2. The placement mixture beats the three-seed mixture of the best placement on test-ID excess (p = 0.35).

This uses the same trained models and test set as §4. It is a side question and is labelled exploratory.
Disclosure: the script was dry-run before this addendum was committed, with 200-step smoke models standing in for
the new arms and ARC-01's real P4 and R4 models. That run showed the real three-seed mixtures (P4 1.300, R4 1.040)
and seed phis (P4 0.575, R4 0.526), which are part of M1's and M2's comparisons. The new arms' numbers were not seen.

# ARC-02 — results: the gain is the cross-time channel, not extra depth

Registered in `PREREG.md` (commit 0d7aa4e3) before any ARC-02 model was trained and before ARC-01's Addendum C was
evaluated. Every verdict below comes from the frozen `score2.py` (output `results/score2.json`) on the frozen
`eval2.py`'s output (`results/eval2.json`). The re-evaluated P4 and R4 equal ARC-01 E3's numbers exactly (maximum
difference 0.0).

## 1. Results

Mean test excess NLL in nats over the exact Bayes filter, three seeds each, all 64x4 and 4000 steps. Lower is better.
f is the share of R4's gain over P4 that an arm recovers on test-ID.

| arm | what it is | test-ID | f | test-LONG | test-SPARSE | accuracy (ID) |
|---|---|---|---|---|---|---|
| P4 | plain | 1.313 | 0 | 1.550 | 0.759 | 0.237 |
| S4 | same-token loop 3->1, 1.5x block compute | 1.319 | **-0.02** | 1.552 | 0.760 | 0.235 |
| R21 | cross-token loop 2->1 (one block) | 1.102 | 0.85 | 1.314 | 0.697 | 0.308 |
| R4 | cross-token loop 3->1 (ARC-01) | 1.064 | 1 | 1.272 | 0.673 | 0.330 |
| R40 | cross-token loop 4->0 (the whole stack) | **0.891** | **1.69** | **1.081** | **0.634** | **0.429** |

The three seeds of each new arm lie within 0.023 of each other on test-ID.

Evaluation-time ablations (test-ID, mean of three seeds):

| model | as trained | channel cut (alpha = 0) | channel from another sequence |
|---|---|---|---|
| R21 | 1.102 | 1.414 | 2.071 |
| R4 | 1.064 | 1.380 | 2.116 |
| R40 | 0.891 | 1.452 | 2.299 |

| S4 | loop run once (as trained) | loop skipped | run twice | run three times |
|---|---|---|---|---|
| test-ID | 1.319 | 1.339 | 1.319 | 1.319 |

Excess by gap since the last revealed state (test-ID):

| arm | gaps 1-2 | 3-4 | 5-8 | 9+ |
|---|---|---|---|---|
| P4 | 1.358 | 1.725 | 1.690 | 0.201 |
| S4 | 1.371 | 1.718 | 1.688 | 0.201 |
| R21 | 1.017 | 1.604 | 1.681 | 0.201 |
| R4 | 1.006 | 1.460 | 1.670 | 0.201 |
| R40 | 0.790 | 1.227 | 1.611 | 0.203 |

| id | expectation (prior) | result |
|---|---|---|
| F1 | the same-token loop recovers less than half of the gain (0.75) | held (f = -0.02) |
| F1b | ... less than a fifth (0.55) | held |
| F2 | with the channel cut, every R4 seed is worse than P4's mean (0.8) | held (1.374-1.385 against 1.313) |
| F2b | a channel from the wrong sequence is worse than none (0.6) | held (2.116 against 1.380) |
| F3a | the whole stack in the loop is at least about as good: f(R40) >= 0.9 (0.5) | held (f = 1.69) |
| F3b | a one-block loop recovers at least half: f(R21) >= 0.5 (0.5) | held (f = 0.85) |
| F4 | R40 beats R4 at gaps 5-8 by at least 0.02 (0.4) | held (0.059) |
| X1 | running S4's loop more often at test time does not help (0.7) | held |

All eight held. Several priors were near 0.5, so this is less of a forecasting feat than it looks; the readings below
matter more than the count.

## 2. What it means

**Extra depth does nothing here; the channel to the next token does everything.** The same-token loop runs layers 1-2
a second time on every token, with 1.5 times R4's block compute. It recovers none of the gain (f = -0.02). Running it
two or three times at test time changes nothing. With a cross-token channel, one block in the loop (R21) already
recovers 85% of R4's gain at the same compute as the plain model.

**The trained looped models rely on the channel and on its content.** Cut the channel and each looped model becomes
worse than a plain model of the same size (1.38-1.45 against 1.31). Its layers were trained to expect the deep state of
the previous token. Feed the channel the previous token of another sequence and they become far worse (2.07-2.30). So
the channel carries information specific to the sequence, not a constant offset or extra capacity.

**More of the stack inside the loop is better.** Gain grows with the loop's span: one block (2->1) f = 0.85, two
blocks (3->1) f = 1, the whole stack (4->0) f = 1.69. R40 is a fully recurrent model: every layer at token t starts
from the top state of token t-1 as well as from its own token. It also reaches further back than R4 (gaps 5-8: 1.611
against 1.670), though most of its lead is still at gaps 1-4.

**Observation (not registered).** R40 at 4000 steps (0.891 test-ID) beats ARC-01's plain 96x8 model trained for 10000
steps (1.101, Addendum C, seed 0 only), with 23% of its parameters and 40% of its training steps. It does not beat
ARC-01's R4 trained for 10000 steps (0.724).

**The cost is parallelism.** None of the cross-token loops adds block computation per token, but every layer inside
the loop must run one token at a time, because token t waits for the top state of token t-1. R40 has no parallel part
at all. Training wall times in this study, measured under the same contention for all three new arms: R21 about 620 s,
S4 about 765 s, R40 about 865 s per 4000 steps. This numpy code runs the looped layers serially either way, so these
times understate the cost of losing parallel training on real hardware.

**How this relates to the published work.** This is what the Feedback Transformer (Fan et al. 2020) and the literature
on state tracking (Liu et al. 2023; Merrill, Petty and Sabharwal 2024) lead one to expect. It is not a new mechanism.
What ARC-02 adds is a clean separation on one task: matched controls show that depth with no cross-time channel gives
nothing, and the channel's content is what the trained model uses. For the lab's question ("can a smaller model with
an enhanced architecture beat a larger conventional one?"), the answer on this task is yes, with the enhancement being
recurrence across tokens learned in training. ARC-01 found that the training-free form on a frozen model does nothing
at this scale.

## 3. Deviations

None from the registered code or run order. ARC-02 trained alongside other studies on the same 4-CPU container (as
registered, two at a time); ARC-03's training started while ARC-02's last runs were finishing. That affects wall times
only.

## 4. Limits

- One synthetic task, built so that tracking a hidden state matters. Nothing here says the same holds for language.
- Tiny models (0.2 M parameters), 4000 steps, three seeds.
- The comparison with the 96x8 model is against one seed and was not registered.
- Wall times come from a shared, contended machine.

## 5. Files

`results/eval2.json` (every model and ablation, all three test sets), `results/score2.json` (scorer output, including
the verdicts), `results/train_logs/` (training curves of the nine new models), `results/eval2.log`.
*Correction (2026-12-18): `results/eval2.log` was never committed, because the repository ignores `*.log`. It is committed as `results/eval2_log.txt`.*

`results/mix.json`: Addendum A's output.

## 6. Addendum A (exploratory): are trained loop placements complementary?

`explore_mix.py`, registered before any ARC-02 evaluation output existed (with the disclosed dry-run exposure of P4's
and R4's own figures). Test-ID only. phi is the correlation of two models' avoidable-error indicators per token.

| | R4 | R40 | R21 | S4 | P4 |
|---|---|---|---|---|---|
| mean phi between its three seeds | 0.526 | 0.544 | 0.585 | 0.587 | 0.575 |
| excess of its three-seed mixture | 1.040 | **0.844** | 1.088 | 1.306 | 1.300 |

Across placements (each mixture uses R4, R40 and R21 once, at three different seeds): mean phi 0.482; mixture excess
0.970, 0.976 and 0.967.

| id | expectation (prior) | result |
|---|---|---|
| M1 | errors differ more across placements than across seeds (0.45) | held (0.482 against 0.552) |
| M2 | the placement mixture beats the best placement's three-seed mixture (0.35) | failed (0.971 against 0.844) |

Different trained placements do make somewhat more different errors than different seeds of one placement. That is
unlike ARC-01 E4, where configurations of one set of weights made nearly the same errors (phi 0.93). But the diversity
does not pay: the placements differ too much in quality, and mixing in the weaker two drags the best one down. Three
seeds of the best placement (0.844, 5% below its single models) beat any mix of placements. On this task, the answer
to "can different configurations of the same model be complementary?" is: a little more diverse, not more useful.

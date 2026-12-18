# ARC-01 — Recirculation and architectural rivals in a small transformer

Registered 2026-12-18, before any model in this study was trained or evaluated. Append-only after commit.
Lane: Architectural Intelligence, applications within ORGANON. Everything here is synthetic and runs in numpy at the
lowest CPU priority on this lab's container. No GPU, no provider calls, no protected or custody material.

## 1. Source and its limits

The published mechanism is "Recirculation" (arXiv 2608.17981, Aug 2026). The paper itself could not be fetched from
this container (arXiv is outside the network allowlist). Its description here comes from search-result excerpts and must
be checked against the paper. Reading used:

* weights frozen; at input step t a shallow layer d receives a share of a deeper layer s's residual from step t-1:
  `h_d(t) <- beta * h_d(t) + alpha * h_s(t-1)`, beta = 1 - alpha by default, d < s;
* swept: alpha, s, d; training-free use lowers perplexity; an adaptive variant (per-dimension coefficient vectors and
  token conditioning, lightly trained, base frozen) is reported to match or beat full fine-tuning;
* prefill becomes serial; generation cost is essentially unchanged.

Why it matters beyond perplexity: in a plain causal transformer information flows only up and forward, so state
computed deep at step t never reaches shallow layers at t+1. Recirculation closes that loop and makes the stack
recurrent across steps. The question here is which problems that makes reachable.

## 2. Task: hidden affine world (HAW), with an exact Bayes oracle

ORGANON's dynamic worlds hide a gain and a starting state. HAW is the discrete version. Per sequence: hidden gain
a in {1..6}, hidden start x_0 in Z_7. Each step: input u_t uniform in Z_7; x_t = (a x_{t-1} + u_t) mod 7. After each
step the state is revealed with probability p_obs. The token at step t encodes (u_t, x_{t-1} if revealed else none);
the target is x_t. Tracking x across unrevealed steps means composing affine maps (a non-abelian group) while also
identifying a from context. The exact Bayes filter over (a, x) gives the optimal predictive distribution; `tasks.py`
implements it and it was checked against brute-force enumeration.

Splits (fixed seeds): train T=24, p_obs=0.35 (fresh draws each step); dev ID (seed 777, 1000 sequences);
test ID (T=24, p_obs=0.35, seed 901, 2000), LONG (T=48, p_obs=0.35, seed 902, 1000), SPARSE (T=24, p_obs=0.12,
seed 903, 2000). All choices are made on dev; test sets are scored once per registered comparison.

Primary metric: excess NLL over Bayes, nats per step, all steps. Secondary: accuracy; avoidable error = model argmax
differs from Bayes argmax; per-gap breakdown (steps since the state was last revealed).

## 3. Models (numpy, hand-written autodiff, checked against finite differences)

Pre-LN causal transformer, no positional encoding, 4 heads, MLP 4x. Adam, batch 32, warm-up 200 steps, cosine to 10%.

| Name | Shape | Params | Training | Seeds |
|---|---|---|---|---|
| P4 | D=64, L=4, plain | 0.20 M | 4000 steps, lr 1e-3 | 0, 1, 2 |
| R4 | D=64, L=4, recirculation s=3 -> d=1 trained from scratch; alpha (init 0.2) and beta (init 1) per-dimension, trainable | 0.20 M | 4000 steps, lr 1e-3 | 0, 1, 2 |
| P8w | D=96, L=8, plain | 0.89 M (4.4x) | 4000 steps, lr 7e-4 | 0 (1 if time) |

## 4. Experiments and written expectations

Probabilities are my own priors, written now so that they can be wrong.

**E1 Reproduce (training-free).** On each P4 seed, grid alpha in {0.05, 0.1, 0.2, 0.3, 0.5} x {convex beta=1-alpha,
additive beta=1} x all 10 (s, d) pairs with 0 <= d < s <= 4 = 100 configurations, scored on dev. The best dev
configuration is scored on the three test sets against plain.
Expectation: in a small model trained without the loop, shallow layers have no reason to read deep residuals, so
training-free recirculation gives little. The best dev configuration lowers test-ID excess NLL by less than 10%
(relative) for at least 2 of 3 seeds (p = 0.75); most configurations with alpha >= 0.3 make it worse (p = 0.85).

**E2 Adapt (retrofit, base frozen).** From P4 seeds 0 and 1: train only alpha, beta (per-dimension) and a
token-conditioned gate (alpha * sigmoid(h_d W + b), W initialised to 0) at s=3 -> d=1 for 1000 steps (lr 1e-3).
Comparator: full fine-tuning of the same checkpoint without recirculation for 1000 steps (lr 3e-4); same data stream.
Expectation: adaptive beats the best training-free configuration on dev (p = 0.85); full fine-tuning beats adaptive
on test-ID (p = 0.65); no directional expectation on SPARSE.

**E3 Reach (small loop against large plain).** R4 vs P4 vs P8w on ID, LONG and SPARSE.
Expectation: mean R4 excess NLL on SPARSE <= 0.7 x mean P4 (p = 0.6); R4 <= P8w on SPARSE (p = 0.55); on ID,
R4 within +/-20% of P4 (p = 0.6).

**E4 Architectural rivals (complementarity).** On P4 seed 0: the plain configuration plus the 5 best dev
configurations from E1 (6 rivals, same weights). Comparator: the 3 independently trained P4 seeds. Measures on test:
mean pairwise phi correlation of avoidable-error indicators; avoidable error of the oracle best-of-K; excess NLL of the
probability-averaged mixture (K=3: plain + 2 best configurations vs the 3 seeds); AUROC of cross-configuration
disagreement (mean Jensen-Shannon divergence to the mixture) for avoidable error, against the plain model's own
1 - max probability, and their combination (logistic, fitted on dev).
Expectation: configurations' errors correlate more than seeds' errors (p = 0.8); a 3-configuration mixture gains less
than a 3-seed mixture (p = 0.8); disagreement AUROC >= 0.65 (p = 0.6) but adds <= 0.02 AUROC over self-confidence
(p = 0.6).

**E5 Self-selected architecture.** Per step, choose among the 6 rivals by (a) lowest predictive entropy, (b) turn
the loop on only when the plain configuration's entropy exceeds tau (tau chosen on dev); compare with plain, the best
fixed configuration and the rivals' mixture.
Expectation: (a) is no better than plain (p = 0.55); (b) recovers at most the best fixed configuration's gain
(p = 0.7); the rivals' mixture improves on plain by less than 5% excess NLL (p = 0.6).

## 5. Reporting

All registered comparisons are reported, including the ones that go against the expectations. Anything chosen after
seeing test numbers is labelled post hoc. Code is in this folder; results are produced by committed code.

## Addendum A (2026-12-18, before any model was trained or evaluated)

The first training launch failed at argument parsing (a launcher bug dropped one argument); no model trained and nothing
was evaluated. Before relaunching, two changes, both registered here first:

1. **Paper form of the mechanism.** The lab's lead on this direction read the paper's printed equations:
   `h_d(t+1) = beta * h_d(t+1) + alpha * f(h_s(t))`, with `f(z) = (||h_d|| / ||z||) * z` (the deep state rescaled to the
   destination's L2 norm), alpha = 0.09 and beta = 1 fixed, and layer pairs at roughly 40-45% (source) and 15-27%
   (destination) of depth. Section 1's reading (a convex blend) was wrong in that respect. `model.py` gains an optional
   norm-matched form (the factor is treated as a constant in gradients; it is used only training-free). E1 adds a
   second grid, scored and reported separately: norm-matched, beta = 1, alpha in {0.03, 0.06, 0.09, 0.15, 0.25},
   all 10 (s, d) pairs, with its own dev-best, plus alpha = 0.09 at that pair. The E1 expectation applies to both grids.
2. **Two predictions from the lab's other sessions, put under test here (their predictions, my priors):**
   * *Access, not capability:* gains from recirculation are larger in the many-sample regime than for a single answer.
     Measured analytically as pass@k = mean(1 - (1 - p_truth)^k), k in {1, 2, 4}. Test: relative error reduction
     (1 - pass@k) from plain to the best dev configuration is larger at k = 4 than at k = 1 on test-ID. My prior: 0.5.
   * *Self-consistency risk:* a model that tracks state internally disagrees with itself less, including where it is
     wrong. Test (E3): across the three seeds of each family, the share of steps with any avoidable error on which all
     three seeds agree on the same wrong answer is higher for R4 than for P4, and seed-disagreement AUROC for
     avoidable error is lower for R4. My prior: 0.5 each.

`retrofit.py` and `evalarc.py` (written before any run) are added to the freeze; `train.py` is unchanged.

## Addendum B (2026-12-18, models training, nothing evaluated)

A second session of this lab read the paper's raw text (not through a summariser) and quoted it: the default is a
*convex* mixture (beta = 1 - alpha) unless stated, and the larger models "critically require a non-convex mixture with
beta = 1"; layer pairs {11,4}, {18,9}, {35,16}; and for single-token response tasks the same mid-size model used a
different pair (16, 5) with alpha = 0.09. So Section 1's convex reading was right as the default, and Addendum A's
"wrong in that respect" overstated it. Changes before E1 runs:

1. E1 adds a third grid, norm-matched *and* convex (beta = 1 - alpha), same alphas and pairs, reported separately.
2. **Task dependence (the paper's undrawn per-task result).** On P4 seed 0 only, the whole 150-configuration sweep is
   repeated on a sparse-observation dev split (500 sequences, T = 24, p_obs = 0.12, seed 778). Measured: whether the
   best configuration differs from the one chosen on the ordinary dev split, and SPARSE-test excess NLL with each.
   My prior that the best configuration differs: 0.6; that the task-specific choice does better on SPARSE test: 0.5.

## Addendum C (2026-12-18, after E1-E5 were evaluated; registered before any model below is trained)

**Why.** In E3, the model trained with the loop (R4, 0.20 M parameters) has about 19% less excess NLL than the plain
model of the same size (P4) and the 4.4x larger plain model (P8w), on every test set. All three trained for the same
4000 steps, and every training loss was still falling at the end. The plain models' losses fell slowly from step 400
on, while R4's fell fast. So E3 may measure how fast each architecture learns, not what it can reach. This addendum
tests that confound. It is a follow-up chosen after seeing E3, and is reported as such.

**Runs.** Seed 0 only, the same code (`train.py`, unchanged), the same data stream and schedule shape, 10000 steps
(2.5x):
`P4_s0_L` (plain 64x4), `P8w_s0_L` (plain 96x8), `R4_s0_L` (loop 3->1, 64x4).
They are evaluated with `eval_long.py` (written before these runs; it calls `evalarc.py`'s own loading, data and
metric functions and reproduces E3's P4_s0 numbers exactly). Training wall time is recorded. At 4000 steps, R4 took
about 1.2x the wall time of either plain model on this machine.

**Expectations (my priors).**

- C1. R4 at 4000 steps still has lower test-ID excess NLL than P8w at 10000 steps (p = 0.55).
- C2. At 10000 steps, R4_L has lower test-ID excess NLL than P8w_L (p = 0.75).
- C3. P8w_L beats P4_L on test-ID by less than 5% relative (p = 0.6).
- C4. The relative gain from 4000 to 10000 steps on test-ID is larger for R4 than for P8w (p = 0.45).
- C5. R4's advantage stays concentrated in the short gaps since the last observation (gaps 1-4). Read it in R4_L
  against P8w_L as the gap-1-2 excess difference exceeding the gap-5-8 difference (p = 0.7).

One seed per model is a stated limit. If C1 fails, the E3 result is a learning-speed result.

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

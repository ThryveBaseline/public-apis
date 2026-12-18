# ARC-04 — When the tool is wrong: learned routing between an internal loop and an external exact tool

Registered 2026-12-18, before any ARC-04 model is trained beyond the smoke runs disclosed in §7. Append-only after
commit. Part of the Architectural Intelligence direction (owner, 2026-12-18): "hybrid internal/external reasoning"
and "could an AI dynamically modify its own cognitive architecture depending on the problem". It also bears on the
discovery-engine direction (2026-12-18): a system "that recognizes when its existing ways of thinking are
insufficient and actively develops or selects a different reasoning mechanism".

## 1. Question

A model has two extra routes into the same layer:

- an internal one, ARC-01's cross-token loop, which is serial and general;
- an external one, an exact symbolic tool, which is parallel and exact for one kind of world but wrong for another.

Each route has a learned gate, and each gate can be priced. Does the model learn to stop consulting the tool where
the tool's model is wrong, and to lean on its own loop there? And can the hybrid be run at a fraction of the cost of
running both routes everywhere?

ARC-03 and ARC-03b found that a priced gate must be warm-started, or it starves the route it guards. ARC-04 uses that
warm start from the outset.

## 2. Worlds, oracle and tool (`tasks4.py`)

Each sequence is one of three kinds, with prior 1/3 each. All use ARC-01's token encoding (u_t, o_{t−1}), target
x_t, and the state revealed with probability p_obs:

- STATIC: x_t = x_0, u_t = 0 (ARC-03's).
- HAW: x_t = (a·x_{t−1} + u_t) mod 7, with a in 1..6 (ARC-01's).
- SHIFT: x_t = (a·x_{t−1} + u_t + c) mod 7, with a and c each in 1..6. This kind lies outside the tool's model.

**Oracle.** The exact predictive under the mixture prior, by enumeration over 301 hypotheses. Development check: with
SHIFT's prior set to 0 it equals ARC-03's 49-hypothesis oracle to 6e−16.

**Tool.** ARC-01's exact HAW Bayes filter. When a revealed state contradicts every HAW hypothesis, the tool restarts
from a uniform gain at the revealed state. It also reports whether it has been contradicted yet.

- On HAW rows it equals ARC-01's `tasks.bayes` to 1e−16 and is never contradicted. Its NLL there (0.473) is below
  the mixture oracle's (0.558), because the tool assumes the kind.
- On SHIFT, 99.5% of sequences have contradicted it by the end, and its NLL is very large.
- On STATIC it is never contradicted, and it is close to right: NLL 0.406 against the oracle's 0.247.

**What the network receives.** The tool's centred log-predictive at each step (7 numbers), built from the same
tokens the network sees. No target information enters.

## 3. Model (`model4.py`) and arms

The model is ARC-01's transformer with D = 64, L = 4, and the loop from layer 3 back to layer 1 (s = 3, d = 1). The
tool route adds `g_tool · W_tool f(t)` at the input of layer 1. The loop is ARC-03's gated recirculation. Both gates
read the shallow state (after layer 0, before either route is added), so all gates are known before the serial step.

| arm | loop | tool | gates | price (loop, tool) |
|---|---|---|---|---|
| P | – | – | – | – |
| R | on | – | – | – |
| T | – | on | – | – |
| RT | on | on | – | – |
| G | gated | gated | warm start: forced open for 2000 of 4000 steps, no price | 0.03, 0.03 after the warm phase |
| G0 | gated | gated | same warm start | 0, 0 |

Seeds 0, 1, 2. ARC-01's schedule and optimiser, batch 32, length 24, p_obs 0.35. The training stream has seed
40000 + seed. `gradcheck4.py` checks every arm's gradients, with both prices, against central differences in
float64. The worst relative error is 1.3e−7.

## 4. Evaluation (`eval4.py`)

The test sets are fresh (seeds 921–923, used nowhere else): ID (2000 × 24, p_obs 0.35), LONG (1000 × 48) and SPARSE
(2000 × 24, p_obs 0.12). For each set, the evaluator reports excess NLL over the oracle and accuracy, by kind and over
the mixture.

On ID it also reports:

- each route forced off, where the model has it;
- for G and G0, the mean gates by kind from t = 3 on;
- the tool gate on SHIFT, split by whether the tool had already been contradicted;
- the model with gates below 0.05 set to exactly 0 (skip, ARC-03b's post-hoc rule, now registered), and the share of
  loop links and tool calls it keeps.

## 5. Expectations (my priors), scored by `score4.py`

All quantities are means of 3 seeds on test-ID. "Mixture" is excess over all three kinds.

- **A1** (the tool is worth having where it is right): T's HAW excess < R's HAW excess. p = 0.9.
- **A2** (the tool is worse than the loop where it is wrong): R's SHIFT excess < T's SHIFT excess. p = 0.6.
- **A3** (complementarity): RT's mixture excess < the smaller of R's and T's. p = 0.7.
- **A4** (primary; priced distrust): G's tool gate on SHIFT positions where the tool has been contradicted is below
  half of its tool gate on HAW positions. p = 0.5.
- **A5** (distrust without a price): the same for G0. p = 0.35.
- **A6** (primary; economy): G's mixture excess is within 5% of RT's, and with skip at 0.05 G keeps at most 70% of
  all route uses (loop links plus tool calls) with no more than 1% extra excess. p = 0.35.
- **A7**: G's loop gate on STATIC is below 0.2. p = 0.6.

**Reading rules.**

- If A4 holds, then in this toy a priced gate learns to stop consulting a symbolic tool once the tool has been caught
  wrong: a learned misspecification check.
- If A4 fails while A2 holds, the network discounts the tool somewhere other than its gate, and the gate is not where
  the distrust lives.
- If A5 also holds, accuracy alone teaches the distrust, without a price.
- If A6 holds, the hybrid can be run at a fraction of the cost of its routes.

A1–A3 are context. A4 and A6 are the claims.

## 6. Prior art (citations can only acquit)

- **Learning to defer.** A classifier learns when to hand a case to an expert, at a cost: Madras, Pitassi & Zemel
  2018; Mozannar & Sontag 2020. Here the "expert" is a tool that is exact on one kind and wrong on another, and the
  deferral is soft and per step.
- **Learning when to call tools.** Toolformer (Schick et al. 2023) judges a call by whether it helps prediction.
- **Gated routing.** Sparsely gated mixture of experts (Shazeer et al. 2017). Priced computation: ACT (Graves 2016).
- **Hybrid physical and learned models.** APHYNITY (Yin et al. 2021) adds a learned residual to an incomplete
  physical model and keeps the residual small. ARC-04 prices the model-based route instead, and asks whether its use
  falls where the model is wrong.
- **Contradiction as a model check.** The tool's contradiction flag is a crude predictive check (Gelman, Meng &
  Stern 1996). The network is never given that flag; the evaluator uses it only to split the gate.

None of these is claimed as new here. What is measured is whether the learned gate tracks the tool's
misspecification in this setting.

## 7. Development disclosed before registration

These runs are not part of any result:

- `gradcheck4.py`;
- the `tasks4.py` self-checks quoted in §2;
- a 400-step smoke run of G (warm start 200, prices 0.03/0.03) and a 200-step smoke run of T, both evaluated with
  `eval4.py` to test the code path.

What the smoke runs showed:

- After 400 steps, G's HAW excess was 0.23 with the tool on and 1.47 with it off.
- Its SHIFT excess was 1.51 with the tool on and 1.22 with it off. Early in training, the tool hurts on SHIFT.
- Its gates were still about 0.97 everywhere. Its prices had acted for 200 steps only.

These observations informed A1's and A2's priors. They say nothing about A4–A7, which depend on training after the
warm phase.

## 8. Run plan (`run4.sh`)

Three lanes, one per seed, each running G, G0, RT, R, T, P in that order. Then `eval4.py` on all 18 models, then
`score4.py`. Models and logs stay outside the repository. CPU only, nice 19, no paid calls, no protected data.

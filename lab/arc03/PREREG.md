# ARC-03 — Does a model learn to switch its own recurrence on for the problems that need it?

Registered 2026-12-18, before any ARC-03 model was trained, and before ARC-02's results existed. Append-only after
commit. Lane: Architectural Intelligence, applications within ORGANON. Synthetic only, numpy, lowest CPU priority, no
GPU, no provider calls, no protected or custody material.

## 1. Question

The owner asked: *could an AI dynamically modify its own cognitive architecture depending on the problem it's
solving?* ARC-01 tried the training-free version (choose a loop configuration per step from the model's own
uncertainty, E5) and it never helped. Its trained loop (R4) helped a great deal on a tracking task (ARC-01 E3 and
Addendum C). The loop has a price: the looped layers run one token at a time, so each token waits for the previous one.

Here one model gets the loop with a learned switch. A scalar gate per token decides how much of token t-1's deep state
enters the shallow layer at token t:

    h_1(t) <- beta * h_1(t) + g_t * alpha * h_3(t-1),    g_t = sigmoid(w . h_1(t) + b)

The gate reads the current token's layer-1 state, which has already attended over the whole history, so it can know
what kind of problem it is in. A gate rounded to 0 cuts the serial link from t-1 to t.

The model is trained on a mixture of two hidden worlds that share one token format:

- **HAW** (ARC-01's hidden affine world): x_t = (a x_{t-1} + u_t) mod 7 with hidden gain a. Tracking it is where the
  loop helped.
- **STATIC**: the hidden state never changes (x_t = x_0) and the input is always 0. Recalling the last revealed value
  is enough; attention does this without any loop.

The kind of world is never given. The exact oracle marginalises over kind, gain and start (49 hypotheses per
sequence). It equals ARC-01's HAW filter to 6e-17 when STATIC has prior 0, and equals an exact rational-arithmetic
enumeration to 4e-16 on a 40-sequence mixture.

Prior art: Adaptive Computation Time (Graves 2016), Skip RNN (Campos et al. 2018), PonderNet (Banino et al. 2021),
Mixture-of-Depths (Raposo et al. 2024) and Mixture-of-Recursions (Bae et al. 2025) learn how much computation to
spend per token, mostly as depth or as skipped tokens. The gate here acts on the cross-time link instead: it decides
whether the model is recurrent at this point, and so whether the next step must wait.

## 2. Arms (64x4, loop 3->1 where present, 4000 steps, seeds 0, 1, 2, same schedule and optimiser as ARC-01)

| arm | what it is |
|---|---|
| P | plain, no loop |
| R | the loop with no gate (ARC-01's R4, retrained on the mixture) |
| G0 | the gated loop, no price on the gate |
| G3 | the gated loop, loss + 0.03 x mean gate (a price of 0.03 nats per token for a fully open link) |

The gate starts open (b = 2, sigmoid 0.88; w = 0). The placement 3->1 is fixed in advance and not chosen from ARC-02's
results: with d = 0 (as in a 4->0 loop) the gate would read only the token's embedding and could not know the kind of
world, so placements with d = 0 are not suitable here. Data: `tasks3.mix`, half STATIC, rng seed 20000 + seed.

Evaluation-time variants of the gated arms: `hard` (gates rounded at 0.5), `force_open` (all gates 1), `force_shut`
(all gates 0).

Code: `tasks3.py`, `model3.py` (imports ARC-01's `model.py` and `ad.py`, unchanged), `train3.py`, `eval3.py`,
`score3.py`, `run3.sh`. Checks before registration, on development data only (none of the test seeds below):
gradient check of the gated loop and the gate price in float64 (worst relative error 5.4e-7 over all parameter
kinds); `force_open` equals the ungated loop and `force_shut` equals alpha = 0 exactly; the ungated path equals
ARC-01's `model.forward` exactly; a 200-step smoke run of `train3.py` and `eval3.py` (not part of any result).
During that check the gate price was first computed in float32, which broke the float64 gradient check; it now uses
the parameters' own precision.

## 3. Measures

Fresh test sets, never used before: ID (2000 sequences, 24 steps, p_obs 0.35, seed 911), LONG (1000, 48 steps, seed
912), SPARSE (2000, p_obs 0.12, seed 913). Excess NLL over the exact oracle, separately for HAW and STATIC sequences;
mean soft gate by kind from step 3 on (the first steps cannot yet tell the kinds apart), and by gap since the last
revealed state within HAW; for the gated arms, the excess with gates rounded, all open and all shut; the share of
serial links the rounded gate keeps. Means over the three seeds; primary set ID.

## 4. Expectations (my priors), written before training

- G1. With a price, the model switches the loop off where it is not needed: in G3, mean gate from step 3 on is below
  0.2 on STATIC and above 0.5 on HAW (p = 0.6).
- G1b. Without a price, the same separation appears in G0 (p = 0.25).
- G2. The switch costs no capability: G3's HAW excess is within 5% of R's (p = 0.6).
- G3. The gain over the plain model survives: G3's HAW excess is at least 10% below P's (p = 0.8).
- G4. Rounding the gate is free: G3's overall excess with rounded gates is within 1% of its soft-gate excess (p = 0.6).
- G5. Savings: G3's rounded gate keeps fewer than 60% of the serial links over the 50/50 mixture (p = 0.55).
- G6. The gate also tracks need inside HAW: G3's mean gate at gaps 1-2 exceeds its mean gate at gaps 9+ by at least
  0.1 (p = 0.35).
- G7. The trained gated model relies on the loop for HAW: shutting every gate raises G3's HAW excess by at least 0.1
  nats (p = 0.75).

What would count as "the model chose its architecture per problem": G1 together with G2 and G7. G1 without G7 would
mean the gate separates the kinds but the loop is not doing the work.

## 5. Limits stated in advance

Two world kinds, one of them trivial for attention; tiny models; 4000 steps; one gate price. The savings are counted
as links cut, not as measured time: this numpy code still runs every token serially. A real saving needs an
implementation that runs the uncut stretches in parallel, which is not built here. STATIC is identifiable from the
inputs alone (they are always 0), so G1 tests whether the gate uses that, not whether it can find a subtle cue.

## 6. Run order

`run3.sh` trains G3, R, G0 and P, seed 0 then 1 then 2, two at a time, then evaluates all twelve with `eval3.py`.
`score3.py` grades G1-G7. Training starts after ARC-02's training ends, so the two studies do not compete for CPU.

## Addendum B — ARC-03b (2026-12-18, after ARC-03's results; registered before any ARC-03b model is trained)

**Why.** ARC-03 failed in a specific way (RESULTS.md): without a price the switch opened on STATIC and shut on HAW;
with a price it shut everywhere by step 400. My hypothesis is starvation. The switch judges the loop by its immediate
benefit, and on HAW the loop has none until it has been trained, which a shut switch prevents. ARC-03b tests the
simplest repair: let the loop earn its keep first. This is a follow-up chosen after seeing ARC-03, and is reported
as one.

**Arms.** `train3b.py`: ARC-03's gated model, except that for the first 2000 of 4000 steps every gate is forced open
and no price is charged (the model trains as the ungated loop R). After that the switch and its price act as in
ARC-03. The gate's bias starts at 4 (sigmoid 0.98) instead of 2, so that the hand-over from forced-open is small.
W3: price 0.03; W0: no price. Seeds 0, 1, 2; same data stream, test sets and `eval3.py` as ARC-03. The comparators R
and P are ARC-03's models, already evaluated (`results/eval3.json`).

**Expectations (my priors).**

- H1. With the warm start and the price, the switch picks per problem the right way: W3's mean gate from step 3 on is
  below 0.2 on STATIC and above 0.5 on HAW (p = 0.45).
- H2. W3 keeps the loop's capability: HAW excess within 5% of R's (p = 0.5).
- H3. Without a price, the warm start reverses ARC-03's inversion: W0's gate is higher on HAW than on STATIC
  (p = 0.4).
- H4. W3's rounded gate keeps under 60% of serial links over the 50/50 mixture, and rounding costs at most 1% of
  excess (p = 0.4).
- H5. W3 relies on the loop for HAW: shutting every gate raises its HAW excess by at least 0.1 (p = 0.6).
- H6. The warm start alone prevents the starvation: W0's HAW excess within 5% of R's (p = 0.55).

If H2 and H6 hold, the starvation reading is supported. If H6 fails while the gate stays open on HAW, the switch
itself costs capability. If W3's gate shuts on HAW again after the warm start, the price is simply higher than the
loop's benefit as this switch sees it, and the starvation reading does not explain ARC-03's G3.

Code: `train3b.py` (train3.py plus the warm start; checked by a 400-step smoke run, not part of any result),
`score3b.py`, `run3b.sh`.

# ARC-01 results: recirculation in a small numpy testbed

Run 2026-12-18. The registration is `PREREG.md` (sections 4 and Addenda A and B). Every
number below comes from the committed code:

- `train.py`, `evalarc.py`, `retrofit.py` wrote the result files in `results/`;
- `score_arc.py` reads those files and states each verdict (`results/verdicts.txt`). It was
  written after the runs and computes nothing new.

Training curves are in `results/train_logs/`.

**One fact frames everything below: the models are weak.** On test-ID:

- the exact Bayes oracle's loss is 0.45 nats;
- the plain 4-layer models sit 1.31 nats above it, with 24% accuracy;
- every training loss was still falling at step 4000.

So this testbed asks what recirculation does to small, partly trained models. It does not ask
what recirculation does to a capable pretrained model, which is the paper's setting.

## The registered expectations

| id | expectation (prior) | result |
|---|---|---|
| E1a | training-free recirculation gains < 10% on test-ID (0.75) | held, all three grids. The best dev configuration changes test-ID excess NLL by −0.03% to +0.28% |
| E1b | most configurations with alpha ≥ 0.3 are worse (0.85) | held (100% worse, every seed) |
| A-task | best configuration differs by task (0.6) | held |
| A-task | the per-task choice is better on SPARSE (0.5) | held, by 0.02% |
| A-access | the training-free gain is larger at pass@4 than pass@1 (0.5) | failed: there is no gain at any k |
| E2a | the trained gate beats the best training-free configuration on dev (0.85) | held on both seeds, by 0.04% and 0.17% |
| E2b | full fine-tuning beats the gate on test-ID (0.65) | held on both seeds (1.2958 vs 1.3083; 1.3118 vs 1.3213) |
| E3a | R4 ≤ 0.7 × P4 on SPARSE (0.6) | failed (0.886) |
| E3b | R4 ≤ P8w on SPARSE (0.55) | held (0.673 vs 0.751) |
| E3c | R4 within ±20% of P4 on ID (0.6) | held at the edge (−19.0%) |
| A-self | unanimous wrong answers more common for R4 (0.5) | not supported: higher on LONG only, not on ID or SPARSE |
| A-self | seed-disagreement AUROC lower for R4 (0.5) | held on all three sets |
| E4a | configurations' errors correlate more than seeds' (0.8) | held (phi 0.93 vs 0.58 on ID) |
| E4b | a 3-configuration mixture gains less than a 3-seed mixture (0.8) | held. The configuration mixture is *worse* than plain |
| E4c | disagreement AUROC ≥ 0.65 (0.6) | failed on every set (0.55–0.60) |
| E4d | disagreement adds ≤ 0.02 AUROC over self-confidence (0.6) | failed on ID and SPARSE, held on LONG |
| E5a | lowest-entropy selection is no better than plain (0.55) | held |
| E5b | the entropy trigger recovers at most the best fixed configuration's gain (0.7) | failed as written: the best fixed configuration is *worse* than plain, and the trigger almost never fires |
| E5c | the rivals' mixture improves on plain by < 5% (0.6) | held (it is worse) |

Several "held" verdicts above are null results: the mechanism does nothing measurable
training-free, and the registered thresholds were met by the absence of an effect.

## The one large effect: the loop trained from scratch (E3)

Mean test excess NLL in nats; lower is better. P4 and R4 have 3 seeds each; P8w has 1.
All trained for 4000 steps.

| model | parameters | ID | LONG | SPARSE | ID accuracy |
|---|---|---|---|---|---|
| P4 plain, 64×4 | 201,792 | 1.313 | 1.550 | 0.759 | 0.237 |
| P8w plain, 96×8 (4.4×) | 894,048 | 1.296 | 1.542 | 0.751 | 0.243 |
| R4 with the loop 3→1, 64×4 | 201,920 | **1.064** | **1.272** | **0.673** | **0.330** |

The small model with the loop beats the 4.4× larger plain model by 18% on ID and LONG and by
10% on SPARSE. The three R4 seeds lie within 0.02 of each other.

What the loop is here: layer 1 at step t receives layer 3's state from step t − 1. That is
recurrence across tokens:

- it adds 128 parameters and no extra layers per token;
- the looped layers must run token by token, so training took about 1.2× the wall time of
  either plain model;
- it gives the network a serial path through which a hidden state can be carried forward.

**Post hoc readings (chosen after seeing the numbers):**

- **Where the gain is.** It sits entirely in the first few steps after an observation:
  - excess NLL at gaps of 1–2 steps: 1.36 → 1.01;
  - at gaps of 3–4 steps: 1.73 → 1.46;
  - at gaps of 5–8 steps: 1.69 → 1.67;
  - at gaps of 9+ steps: unchanged.

  The loop helps the model carry a freshly observed state forward a few steps. That is what
  the task's hidden affine dynamics require.
- **Pass@k, applied to the trained loop instead of the training-free one.** R4 against P4
  on test-ID reduces 1 − pass@k by:
  - 9% at k = 1;
  - 14% at k = 2;
  - 19% at k = 4.

  The direction is the one the other sessions predicted (a larger gain in the many-sample
  regime), but this is not the registered test.

**Prior art.** Feeding higher-layer states from earlier positions into lower layers is the
Feedback Transformer (Fan et al., "Addressing Some Limitations of Transformers with Feedback
Memory", 2020). That paper reported small feedback models beating larger plain transformers
on tasks that need state tracking. The limits of plain transformers on state tracking are
studied in "Transformers Learn Shortcuts to Automata" (Liu et al., 2023) and "The Illusion of
State in State-Space Models" (Merrill, Petty and Sabharwal, 2024). E3 is a small,
preregistered replication of that direction. It is not a new mechanism.

**The confound, and the control.** All three model kinds were still improving at step 4000,
and the plain models improved slowly from step 400 on. E3 may therefore measure how fast each
architecture learns rather than what it can reach. Addendum C (registered in `PREREG.md`
before training, commit 6d5de768) trains seed 0 of each kind for 10000 steps. If R4 at 4000
steps no longer beats P8w at 10000 steps, E3 is a learning-speed result. The Addendum C
results will be added below when they finish.

## What did not work

- **Training-free recirculation.** It does nothing useful at this scale, in any of the 150
  configurations per seed: convex, additive, norm-matched, and norm-matched convex. Larger
  alpha only hurts.
- **A trained gate on a frozen base (E2).** It learned a small alpha: 0.06 on seed 0 and 0.10
  on seed 1, with beta about 1. It gained 0.04–0.2%. Spending the same steps on ordinary
  fine-tuning gained about 1%.
- **Different architectural configurations of the same weights as complementary
  intelligences (E4).** Their errors are almost the same (phi 0.93). Their mixture is worse
  than the plain model, and their disagreement is a weak error signal (AUROC 0.55–0.60).
  Independently trained seeds are far more diverse (phi 0.49–0.69), and their mixture helps.
  At this scale, the answer to "can configurations of one model be complementary?" is no.
- **Choosing the configuration per step by the model's own uncertainty (E5).** It never beat
  the plain model by more than 0.001%.

## Limits

- Weak models, one synthetic task family, numpy only, CPU only.
- P8w has a single seed.
- E3 has a training-length confound; Addendum C tests it. (Correction, after Addendum C: it
  did; the confound does not explain the gap. See the Addendum C results below.)
- The E3 models were trained with the `model.py` that preceded Addendum A. The only
  difference is an optional norm-matched branch used only training-free, so the training
  computation is identical. Addendum C trains with the current file.
- Nothing here bears on large pretrained language models. The mechanism the paper reports
  for them (training-free recirculation) showed no effect here. That is consistent with my
  expectation that a model trained without the loop has no reason to read deep states in
  shallow layers.

## Addendum C results (2026-12-18): the gap is not a learning-speed effect

Seed 0 of each kind, 10000 steps, evaluated with the registered `eval_long.py` (output
`results/addC.json`, training logs `results/train_logs/*_L.jsonl`). Test excess NLL in nats,
lower is better:

| model | steps | test-ID | test-LONG | test-SPARSE | accuracy (ID) | training wall time |
|---|---|---|---|---|---|---|
| P4 plain 64x4 | 4000 | 1.309 | 1.547 | 0.757 | 0.238 | — |
| P8w plain 96x8 | 4000 | 1.296 | 1.542 | 0.751 | 0.243 | — |
| R4 loop 3->1, 64x4 | 4000 | 1.073 | 1.278 | 0.676 | 0.325 | — |
| P4_L | 10000 | 1.160 | 1.431 | 0.712 | 0.278 | 1550 s |
| P8w_L | 10000 | 1.101 | 1.366 | 0.699 | 0.307 | 4704 s |
| R4_L | 10000 | **0.724** | **0.886** | **0.594** | **0.508** | 2122 s |

| id | expectation (prior) | result |
|---|---|---|
| C1 | R4 at 4000 steps beats P8w_L on test-ID (0.55) | held (1.073 vs 1.101) |
| C2 | R4_L beats P8w_L (0.75) | held (0.724 vs 1.101, 34% lower) |
| C3 | P8w_L beats P4_L by less than 5% (0.6) | failed, narrowly (5.1%) |
| C4 | relative 4k->10k gain larger for R4 than P8w (0.45) | held (33% vs 15%) |
| C5 | R4_L's lead larger at gaps 1-2 than at 5-8 (0.7) | held (0.386 vs 0.248 nats) |

**What it means.** The E3 result is not a learning-speed effect. With 2.5 times the training,
the looped model's lead grew: for seed 0, from 18% to 38% less excess than the same-size plain
model (19% was the three-seed mean at 4000 steps), and
34% less than the plain model with 4.4 times the parameters. The small looped model at 4000
steps still beats the large plain model at 10000.

The reach grew too. At 4000 steps, R4's gain sat at gaps 1-4 since the last revealed state.
At 10000 steps, R4_L also gains at gaps 5-8 (1.434 against 1.682 for P8w_L), while the plain
models barely moved there (1.69 -> 1.68). Gaps 9 and above stay at about 0.20 for all models;
by then the hidden state has mixed and little is left to track.

**Cost.** Wall times were measured on a contended 4-CPU container (other studies were running)
and are only rough. R4_L took 1.4 times P4_L's wall time, and P8w_L 3.0 times. The loop does
not add block computation, but it runs the looped layers one token at a time, so it gives up
training parallelism over the sequence.

**Limits.** One seed per kind, one task, tiny models. Training losses were still falling at
10000 steps for all three, so the ceiling is still not measured. Whether the gain comes from
the cross-time channel or from extra depth is the separate question of ARC-02 (registered in
`lab/arc02/PREREG.md`, commit 0d7aa4e3, before these Addendum C numbers were seen).

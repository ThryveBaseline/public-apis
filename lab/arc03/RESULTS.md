# ARC-03 — results: the learned switch picks per problem, but backwards, and a price shuts it

Registered in `PREREG.md` (commit 960228e8) before training. Verdicts come from the frozen `score3.py` (output
`results/score3.json`) on the frozen `eval3.py`'s output (`results/eval3.json`).

## 1. Results

Test-ID, mean of three seeds. Excess NLL over the exact mixture oracle, by kind of world. The three seeds of each arm
agree closely (HAW excess within 0.03 of each other in every arm).

| arm | HAW excess | STATIC excess | mean gate on HAW (step 3+) | mean gate on STATIC (step 3+) |
|---|---|---|---|---|
| P, plain | 1.363 | 0.0008 | — | — |
| R, loop without gate | **1.219** | 0.0009 | (always 1) | (always 1) |
| G0, gated, no price | 1.337 | 0.0008 | **0.22** | **0.90** |
| G3, gated, price 0.03 | 1.365 | 0.0007 | 0.000001 | 0.0000001 |

| id | expectation (prior) | result |
|---|---|---|
| G1 | with a price, gate < 0.2 on STATIC and > 0.5 on HAW (0.6) | **failed**: the gate shut everywhere |
| G1b | the same without a price (0.25) | **failed**: separated, but the wrong way round |
| G2 | G3's HAW excess within 5% of R's (0.6) | failed (1.365 against 1.219) |
| G3 | G3's HAW excess at least 10% below P's (0.8) | failed (1.365 against 1.363) |
| G4 | rounding the gate is free (0.6) | held, but vacuously: every gate is already 0 |
| G5 | the rounded gate keeps under 60% of serial links (0.55) | held, but vacuously: it keeps none |
| G6 | the gate tracks need inside HAW (0.35) | failed |
| G7 | shutting the gate hurts G3 on HAW by at least 0.1 (0.75) | failed (no change: the gate was already shut) |

The registered test of "the model chose its architecture per problem" (G1 with G2 and G7) failed. The two that held
did so only because the gate was shut everywhere.

## 2. What happened

**Without a price, the switch learned a sharp per-problem rule, but the opposite of the useful one.** On every seed,
G0's gate stayed mostly open on the STATIC world (0.88-0.91), where the loop is not needed, and mostly shut on the
tracking world (0.17-0.24), where the ungated loop gives the whole gain. The model does tell the two worlds apart
without being told, and its architecture does differ by problem. It just uses that the wrong way. Its HAW excess
(1.337) recovers only 18% of the ungated loop's gain over plain (1.363 -> 1.219).

**With a price, the switch closed within the first 400 steps** (mean gate 0.65 at step 200, 0.02 at step 400, then
about 0) on every seed, before the loop had become useful. G3 ended as a plain model. Forcing its gates open at test
time makes HAW worse (1.393), because it never learned to use the channel.

**Why, as a hypothesis (not tested here).** The gate follows the loop's immediate benefit, not its eventual benefit.
Early in training, the previous token's deep state is useful at once on STATIC: it holds the remembered value, and
copying it forward is all that world needs. On HAW the same state is, early on, an untrained summary of a changing world,
so it adds noise. The gate closes on HAW, which stops the loop learning to track HAW, which keeps it useless there: a
self-reinforcing starvation. With a price, nothing pays for the loop early, so it closes everywhere. This is the same
family of failure as routing collapse in mixture-of-experts models (Shazeer et al. 2017), where balancing losses and
noise are the usual repairs.

**What this means for the owner's question.** "Could an AI dynamically modify its own cognitive architecture depending on
the problem?" Here the model did change its architecture by problem, unprompted, and that hurt. A learned switch
judges an architecture by what it does now, and an architecture that pays off only after learning gets switched off
before it can. Any self-modifying design needs a way to let a configuration earn its keep before it is judged. ARC-03b
(registered next) tests the simplest such way: train with the loop forced open first, then let the switch and its
price act.

## 3. Deviation

`PREREG.md` §6 said ARC-03's training would start after ARC-02's ended. It started earlier, while ARC-02's last runs
were still training, so the two shared the CPU. This changes wall times only; code, data, seeds and order are as
registered.

## 4. Limits

- Two world kinds, one trivial for attention; tiny models; 4000 steps; one price.
- The cause above is a hypothesis drawn from the training curves, not a tested claim.
- Wall times (P about 500 s, the loop arms 680-740 s per 4000 steps) come from a contended machine.

## 5. Files

`results/eval3.json`, `results/score3.json`, `results/train_logs/` (with the gate's mean every 200 steps),
`results/eval3.log`.

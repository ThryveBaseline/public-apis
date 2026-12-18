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
*Correction (2026-12-18): `results/eval3.log` was never committed, because the repository ignores `*.log`. It is committed as `results/eval3_log.txt`.*

## 6. ARC-03b results (PREREG Addendum B)

Scored by the frozen `score3b.py` on `results/eval3b.json`, with ARC-03's R and P (`results/eval3.json`) as
comparators. The numbers below are means of 3 seeds on the test-ID set, HAW excess NLL over the exact oracle. f is the
share of the loop's gain kept: (P − arm) / (P − R).

| arm | training | HAW excess | f | LONG | SPARSE | gate on HAW | gate on STATIC | all gates shut |
|---|---|---|---|---|---|---|---|---|
| P | no loop | 1.3631 | 0 | 1.5746 | 0.8026 | — | — | — |
| R | loop, no switch | 1.2194 | 1 | 1.4145 | 0.7422 | — | — | — |
| G3 (ARC-03) | switch priced from step 1 | 1.3651 | −0.01 | 1.5752 | 0.8028 | ~0 | ~0 | 1.3651 |
| W0 | loop forced open for 2000 steps, then switch, no price | 1.2196 | 1.00 | 1.4148 | 0.7423 | 0.983 | 0.984 | 1.389 |
| W3 | same, then switch priced at 0.03 | 1.2393 | 0.86 | 1.4378 | 0.7512 | 0.430 | 0.009 | 1.385 |

STATIC excess is 0.0007–0.0009 in every arm. W3 by seed:

| seed | HAW excess | f | gate on HAW | gate on STATIC |
|---|---|---|---|---|
| 0 | 1.2179 | 1.01 | 0.53 | 0.012 |
| 1 | 1.2211 | 0.99 | 0.43 | 0.008 |
| 2 | 1.2789 | 0.59 | 0.33 | 0.008 |

**Verdicts.**

| hypothesis | prior | verdict | detail |
|---|---|---|---|
| H1 (switch picks per problem: STATIC gate < 0.2 and HAW gate > 0.5) | 0.45 | **failed** | The STATIC half held (0.009). The HAW half missed (0.430); one seed is above 0.5, two are below. |
| H2 (W3 within 5% of R on HAW) | 0.5 | **held** | 1.239 ≤ 1.280 |
| H3 (without a price, W0's gate is higher on HAW) | 0.4 | **failed** | 0.9833 against 0.9837: no selectivity at all |
| H4 (rounded gate keeps < 60% of links and costs ≤ 1%) | 0.4 | **failed** | It keeps 14% of links, but rounding raises the mixture's excess from 0.613 to 0.668 (+9%). |
| H5 (W3 relies on the loop: shutting it costs ≥ 0.1) | 0.6 | **held** | +0.146 |
| H6 (warm start alone prevents starvation: W0 within 5% of R) | 0.55 | **held** | 1.2196 against 1.2194 |

By the registered reading rule, H2 and H6 both held, so **the starvation reading is supported**. W3's gate did not
shut on HAW after the warm start.

**What changed between ARC-03 and ARC-03b.** The model, the price (0.03), the data and the steps are the same. Only
the order differs.

- Charge from the start (G3): the gate shut everywhere by step 400, and the loop's gain was lost (f −0.01).
- Let the loop train first, then charge (W3): the gate shut where the loop is useless (STATIC, 0.009) and stayed
  partly open where it pays (HAW, 0.43). It kept 86% of the gain on average: 101%, 99% and 59% by seed.

The price is what makes the switch selective. Without it (W0) the gate stays open everywhere. With the warm start,
ARC-03's inversion (G0 open on STATIC, shut on HAW) does not appear.

Charging a compute penalty only after a warm-up is ordinary practice elsewhere, for example gradual pruning schedules
(Zhu & Gupta 2017). What is measured here is that, in this setting, the order alone decides between losing the loop
and keeping it selectively.

**The switch is a dial, not a switch.**

- On HAW the gate settles at 0.33–0.53 depending on the seed. It barely changes with the time since the last revealed
  state (seed 0: 0.56 at gap 1–2, 0.46 at gap 9 or more), so it selects by kind of problem, not by moment.
- The network has scaled itself to the gate's value. Forcing W3's gates fully open gives HAW excess 1.32–1.36, almost
  as bad as shutting them (1.38–1.40), against 1.22–1.28 with the learned values.
- So H4's rounding rule, which sends every gate to 0 or 1, was the wrong instrument for compute savings. The rule that
  matters is "skip the link where the gate is small, keep its learned value elsewhere". That is checked post hoc
  below, labelled as such.

Seed 2 settled lower (gate 0.33) and kept only 59% of the gain. Where the price and the benefit balance varies by
seed.

**What this means for the owner's question.** In this toy, a model can learn to configure its own recurrence by kind of
problem: off where it is useless, partly on where it pays, at a small cost in capability (86% of the loop's gain kept).
It does so only when the configuration is allowed to prove itself before it is charged. ARC-03 and ARC-03b together
give the design rule for self-modifying architecture found here: judge a configuration only after it has had the
chance to learn. ARC-03's §4 called the cause "a hypothesis drawn from the training curves". ARC-03b is the test of
that hypothesis, and it held.

**Limits (ARC-03b).**

- Three seeds, one price, one warm length (half the steps), tiny models, two world kinds.
- The selection is between kinds that the token stream reveals. Within HAW the gate does not track difficulty.
- During the warm phase the W arms train as R, so W0 matching R is partly by construction.
- Wall times (about 688 s per run) come from a contended machine: this lab's ORO-MOTOR post-hoc jobs shared the CPU.
- No compute saving is shown yet. With soft gates every link still runs.

**Files.** `results/eval3b.json`, `results/score3b.json` (`score3b.py` re-run on the committed `eval3b.json`),
`results/eval3b.log`, and `results/train_logs/W0_s*.jsonl` and `W3_s*.jsonl`.
*Correction (2026-12-18): `results/eval3b.log` was never committed, because the repository ignores `*.log`. It is committed as `results/eval3b_log.txt`.*

### 6b. Post hoc: skip the link where the gate is small

This was written after ARC-03b was scored and is not registered. `posthoc/skip_sweep.py` leaves the frozen
`model3.py` unedited: it runs a copy in which a gate below τ becomes exactly 0, and every other gate keeps its learned
value. It uses the test-ID set and the scoring of `eval3.py`, on W3's three seeds. Its expectations were written in
its header before it ran. The output is in `posthoc/skip_sweep.json`.

| τ | STATIC links kept | HAW links kept (by seed) | mixture links kept | change in mixture excess vs. soft gate |
|---|---|---|---|---|
| 0.02 | 17%, 10%, 0% | 98%, 93%, 96% | 57%, 51%, 48% | ≤ +0.001% |
| 0.05 | 0 in every seed | 96%, 90%, 93% | 47%, 45%, 46% | ≤ +0.004% |
| 0.1 | 0 | 95%, 88%, 92% | 47%, 44%, 46% | ≤ +0.005% |
| 0.2 | 0 | 95%, 86%, 89% | 47%, 43%, 44% | +0.004%, +0.022%, +0.093% |

Expectations:

- K1 (at 0.05, under 5% of STATIC and over 95% of HAW links kept, in every seed) failed: STATIC was 0, but HAW in two
  seeds was 90% and 93%.
- K2 (the mixture's excess rises by at most 1% at 0.05) held.
- K3 (at 0.2, HAW excess rises by over 1% in some seed) failed: the largest rise was 0.09%.

**Reading.** At τ = 0.05 every serial link on STATIC is cut, and 4–10% of HAW's are cut as well. Together that is
53–55% of the mixture's serial links, at no measurable cost (at most +0.004% excess). The gate reads only shallow,
parallel-computed state, so all of a sequence's gates are known before the serial step. A STATIC sequence whose gates
are all below τ can therefore skip the serial loop entirely and run as the plain, fully parallel model.

That is a compute saving the soft gate earns. H4's rounding rule could not show it. It applies only once the warm
start has let the loop prove itself (W3); ARC-03's cold-priced gate saved compute by giving up the loop's whole gain.

Which HAW links the gate cuts at no cost was not examined. The gate's mean by gap is nearly flat (§6), so these are
not simply the links right after a revealed state.

**Limit.** "Saving" here counts links skipped. Wall time on real hardware depends on batching sequences of mixed
kinds, and that was not measured.

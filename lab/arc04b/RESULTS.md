# ARC-04b — Results

Run 2026-12-18 from the registration commit (53dedb45). 12 models (4 arms × 3 seeds, 4000 steps each), CPU only.

What is in `results/`:
- `eval4b_s0.json`, `eval4b_s1.json`, `eval4b_s2.json`: the evaluator's output, one file per seed lane.
- `score4b.json`: re-run by `score4b.py` from those committed files and ARC-04's committed `eval4.json`. It is
  identical to the run's own score.
- `run4b_log.txt` and `eval4b_log.txt`.
- `train_logs/`: the `{"it"` lines only.

**Deviation from the run plan.** The three seed lanes ran their evaluations at the same time. Seed 1's evaluation was
killed by the container's memory limit before it wrote its file, so the run script's scoring step failed. I re-ran
seed 1's evaluation alone with the same frozen script and models, then scored. Nothing else changed. The log records
both attempts.

## 1. Verdicts (means of 3 seeds, test-ID)

| | claim | prior | verdict |
|---|---|---|---|
| B1 | primary: GS's tool gate on contradicted SHIFT < ½ × its tool gate on HAW | 0.55 | **held** (0.079 vs 0.274; by seed 0.137/0.262, 0.046/0.293, 0.054/0.268; seed 0 alone would miss at a ratio of 0.52) |
| B2 | ceiling: the same for GF | 0.85 | **failed** (0.280 vs 0.360) |
| B3 | primary: GS's mixture excess ≤ 0.98 × G's | 0.5 | **failed** (0.4519 vs 0.4501 needed; 1.6% better than G) |
| B4 | TS's SHIFT excess ≤ T's − 0.02 | 0.6 | **failed** (1.2855 vs 1.2761 needed; 0.011 better) |
| B5 | GS0 meets B1's criterion | 0.4 | **failed** (0.753 vs 0.995; seeds 1 and 2 fell to 0.65 and 0.67) |
| B6 | GS's mixture excess < T's | 0.5 | **held** (0.4519 vs 0.4571) |
| B7 | GF's mixture excess ≤ 0.98 × G's | 0.65 | **failed** (0.4580) |

## 2. Excess NLL over the exact oracle (test-ID, mean of 3 seeds)

| arm | mixture | STATIC | HAW | SHIFT | SHIFT, tool forced off | LONG | SPARSE |
|---|---|---|---|---|---|---|---|
| G (ARC-04) | 0.4593 | 0.0006 | 0.0290 | 1.2933 | 1.2150 | 0.5482 | 0.1602 |
| T (ARC-04) | 0.4571 | 0.0008 | 0.0187 | 1.2961 | 1.2112 | 0.5467 | 0.1578 |
| GS | 0.4519 | 0.0005 | 0.0152 | 1.2844 | 1.2131 | 0.5437 | 0.1560 |
| GS0 | 0.4492 | 0.0006 | 0.0074 | 1.2837 | 1.2099 | 0.5428 | 0.1527 |
| GF | 0.4580 | 0.0005 | 0.0267 | 1.2917 | 1.2139 | 0.5473 | 0.1600 |
| TS | 0.4498 | 0.0005 | 0.0074 | 1.2855 | 1.2109 | 0.5425 | 0.1530 |

Gates from t = 3 on:

| arm | loop HAW | tool STATIC | tool HAW | tool SHIFT, contradicted | tool SHIFT, not yet | skip: routes kept | skip: tool kept on contradicted SHIFT |
|---|---|---|---|---|---|---|---|
| GS | 0.000 | 0.024 | 0.274 | 0.079 | 0.281 | 28.7% | 42.1% |
| GS0 | 0.988 | 0.994 | 0.995 | 0.753 | 0.990 | 98.6% | 88.5% |
| GF | 0.053 | 0.023 | 0.360 | 0.280 | 0.332 | 41.7% | 100% |

GS shut its loop entirely in all three seeds. Skip cost it nothing measurable (0.4519 either way).

## 3. What happened

**Given the record in context, the priced gate learned to stop consulting a tool once the tool had been caught wrong
(B1).** ARC-04's gate could not see the record and did not do this. So ARC-04's failure was at least partly one of
visibility. The effect is clear in two seeds and marginal in the third.

**But closing the gate after the contradiction saves almost nothing.** This is the main finding, and I did not expect
it. A post-hoc split (`posthoc/split4b.py`, `posthoc/split4b.json`) separates SHIFT positions into those where the
tool has already been contradicted and those where it has not yet been:

| arm | HAW | SHIFT, contradicted: tool on / off | SHIFT, not yet: tool on / off |
|---|---|---|---|
| G | 0.032 | 1.815 / 1.806 | 0.355 / 0.022 |
| T | 0.021 | 1.814 / 1.804 | 0.372 / 0.020 |
| GS | 0.016 | 1.801 / 1.803 | 0.361 / 0.027 |
| GS0 | 0.009 | 1.800 / 1.803 | 0.361 / 0.019 |
| GF | 0.029 | 1.811 / 1.805 | 0.360 / 0.022 |
| TS | 0.009 | 1.799 / 1.803 | 0.371 / 0.021 |

(Excess from t = 3 on. 76.7% of SHIFT positions from t = 3 on are already contradicted.)

- **After the contradiction**, every arm is equally lost, with the tool on or off (about 1.80 nats). The tool restarts
  and its output becomes uninformative, and no route models SHIFT. Most of every arm's mixture excess is here.
- **Before the contradiction**, following the tool costs about 0.36 nats per position against about 0.02 with it off.
  This is where the tool does its harm. At those positions the record shows nothing wrong yet.

A misspecification check that fires on contradiction acts only where nothing is left to save. Almost all of
ARC-04's post-hoc kind-routing headroom (6%) sits at positions where no evidence yet exists.

**What the record bought instead was trust where the tool is right.** HAW excess halved:
- G 0.032 → GS 0.016;
- T 0.021 → TS 0.009;
- GS0 0.009.

A history of reveals that never surprised the tool lets the network rely on it more. That, and not the closing gate,
is where B6's gain comes from.

**The gate is not needed for that gain.** TS, which has no gate and keeps the tool always on, matches GS0 (0.4498 vs
0.4492) and beats GS (0.4519). Pricing the gate cost about 0.6% here, and saved route uses (GS keeps 28.7% of them,
against 41.6% for ARC-04's G).

**B2's "ceiling" was not a ceiling.** GF was handed the contradiction flag through a single scalar weight per gate,
starting at 0. Under Adam each step moves a parameter by at most about the learning rate. In the 2000 priced steps,
with the decaying schedule, a scalar can therefore travel at most about 0.53. GF's learned tool-flag weights are
−0.43, −0.38 and −0.43 (loop: −0.39, −0.39, −0.38). Each moved steadily in the right direction and covered roughly
three quarters of that maximum. The arm was limited by its parametrisation and step size, not by the signal.

I chose that parametrisation without checking the travel limit. B2's failure says nothing about whether a gate can
use a handed-in verdict, and I am not counting it against B1. Given B1 and the split above, I would not spend a run on
a fixed GF.

**Without a price, the record still taught partial distrust** (GS0: 0.75 on contradicted SHIFT against 0.99 on HAW).
It was not enough for B5's threshold.

## 4. What this means for the questions asked

- *Can a model reconfigure itself depending on the problem?* Given the evidence, yes: in this toy a priced gate
  learned to drop a tool that its record had shown wrong. The reconfiguration was correct and useless at once.
  Choosing among existing routes cannot help where no route models the world. Here that is the 77% of SHIFT positions
  after contradiction, which is most of the remaining loss.
- The discovery-engine question ("recognise when existing ways of thinking are insufficient and develop or select a
  different one") splits accordingly:
  - *recognising* was learnable from the record;
  - *selecting* bought nothing;
  - *developing* a new mechanism is the only lever left, and no arm had one.
- For tool use in general: a wrong tool's cost lands before the evidence that it is wrong. So trust has to be
  calibrated before contradiction, from the prior over worlds and the accumulating record. Here that showed up as the
  gain on HAW.

The next question this points to is a mechanism that is extended when contradicted, rather than switched off. An
example: a tool that searches a small grammar of model edits when its record shows a contradiction. It must be
registered before it is run.

## 5. Limits

- Same toy family, model size, step budget and seeds as ARC-04. G and T are reused from ARC-04, not re-trained.
- B1 holds on the mean. Seed 0 alone is marginal (0.52).
- `posthoc/split4b.py` is post hoc, written after scoring.
- GF's parametrisation made it unfit as a ceiling (§3).
- No arm learned SHIFT itself (SHIFT accuracy 0.15–0.16). Every statement about SHIFT is about how arms fail on it.

# ARC-04 — Results

Run 2026-12-18 from the registration commit (PREREG.md, FREEZE.sha256), CPU only, 18 models (6 arms × 3 seeds,
4000 steps each). `results/eval4.json` is the evaluator's output; `results/score4.json` was re-run by `score4.py` from
that committed file; `results/eval4_log.txt` is the evaluator's per-model line; `results/train_logs/` holds the
training curves (the `{"it"` lines only).

## 1. Verdicts (means of 3 seeds, test-ID)

| | claim | prior | verdict |
|---|---|---|---|
| A1 | T's HAW excess < R's | 0.9 | **held** (0.019 vs 1.326) |
| A2 | R's SHIFT excess < T's | 0.6 | **held** (1.246 vs 1.296) |
| A3 | RT's mixture < min(R, T) | 0.7 | **held**, narrowly (0.4536 vs 0.4571; every seed) |
| A4 | primary: G's tool gate on contradicted SHIFT < ½ × its tool gate on HAW | 0.5 | **failed** (0.395 vs 0.387) |
| A5 | A4 for G0 | 0.35 | **failed** (0.987 vs 0.987) |
| A6 | primary: G within 5% of RT; skip keeps ≤ 70% of route uses at ≤ 1% extra excess | 0.35 | **held** (0.4593 ≤ 0.4763; 41.6% kept; +0.02%) |
| A7 | G's loop gate on STATIC < 0.2 | 0.6 | **held** (0.0014) |

## 2. Excess NLL over the exact oracle (test-ID, mean of 3 seeds)

| arm | mixture | STATIC | HAW | SHIFT | LONG | SPARSE |
|---|---|---|---|---|---|---|
| P | 0.8463 | 0.0006 | 1.3299 | 1.2465 | 1.0745 | 0.3450 |
| R | 0.8450 | 0.0005 | 1.3262 | 1.2464 | 1.0730 | 0.3444 |
| T | 0.4571 | 0.0008 | 0.0187 | 1.2961 | 0.5467 | 0.1578 |
| RT | 0.4536 | 0.0010 | 0.0157 | 1.2885 | 0.5453 | 0.1560 |
| G | 0.4593 | 0.0006 | 0.0290 | 1.2933 | 0.5482 | 0.1602 |
| G0 | 0.4536 | 0.0010 | 0.0156 | 1.2885 | 0.5453 | 0.1560 |

Gates, from t = 3 on (G per seed in brackets):

| | loop STATIC | loop HAW | loop SHIFT | tool STATIC | tool HAW | tool SHIFT, contradicted | tool SHIFT, not yet |
|---|---|---|---|---|---|---|---|
| G | 0.001 | 0.059 (0.003 / 0.122 / 0.051) | 0.057 | 0.023 | 0.387 (0.357 / 0.387 / 0.417) | 0.395 (0.365 / 0.394 / 0.425) | 0.358 |
| G0 | 0.985 | 0.976 | 0.976 | 0.979 | 0.987 | 0.987 | 0.988 |

Routes switched off (forced to 0), test-ID mixture / SHIFT excess, mean of 3 seeds:

| arm | as trained | tool off | loop off |
|---|---|---|---|
| T | 0.4571 / 1.2961 | 1.116 / 1.2112 | – |
| RT | 0.4536 / 1.2885 | 1.005 / 1.2111 | 0.576 / 1.2422 |
| G | 0.4593 / 1.2933 | 0.865 / 1.2150 | 0.528 / 1.2742 |

## 3. What happened

**The gate learned what it could see, not what mattered.** G's tool gate shut on STATIC (0.023) and stayed at the
same level on HAW and on SHIFT (0.387 vs 0.395), whether or not the tool had already been contradicted. STATIC is
visible in the tokens themselves (its inputs are all zero). Whether the tool is wrong is not: it shows only in the
tool's own track record, its predictions against the states later revealed. Both gates read the shallow state after
layer 0, which is computed from the tokens alone. So the gate never saw the tool's output. To notice the
contradiction it would have had to recompute the HAW filter from the raw tokens in one layer. That is a design limit
of this registration, and the failure of A4 is evidence about it, not about gated routing in general.

**The distrust does not live elsewhere either, at least not fully.** By the reading rule (A4 failed, A2 held), the
network should have discounted the tool somewhere other than its gate. It did, but only partly. On SHIFT, every
tool-trained arm did worse with the tool on than with it forced off: T 1.296 vs 1.211, G 1.293 vs 1.215. A router that
knew each sequence's kind and switched the tool off on SHIFT alone would have reached 0.4276 for T and 0.4320 for G, a
6% gain on the mixture (`posthoc/kind_route.py`, post hoc, not registered; it uses the true kind, which no model
sees).

**The economy (A6) is real but modest, and it came from STATIC.** With skip at 0.05, G kept 41.6% of all route uses
(33.6 / 46.3 / 44.9% by seed) at +0.02% excess. Nearly all of the saving is the tool and the loop shut on STATIC
rows, plus the loop shut almost everywhere in seed 0. A6 compared G with RT, which runs both routes everywhere. The
fairer baseline is T, which runs only the tool: G uses about 17% fewer routes than T (0.416 against T's 0.5 of the
two-route maximum) and is 0.5% worse (0.4593 vs 0.4571).

**The loop is weak in this mixture at this budget.** R is barely better than P (0.8450 vs 0.8463), unlike ARC-01 and
ARC-03b on pure HAW. RT beats T by 0.8% only. Yet the networks that have a loop come to depend on it: forcing it off
costs RT 0.12 nats and G's seed 1 0.20 nats on the mixture. This repeats ARC-03's finding that a route the network
depends on is not therefore a route that helps.

**Without a price the gates stay open.** G0 kept every gate near 0.98, and with skip it kept 100% of route uses; it
is indistinguishable from RT (0.4536 both). Accuracy alone taught no distrust (A5).

**Accuracy on SHIFT** stayed near chance (1/7 ≈ 0.143) for every arm: P 0.134, R 0.135, T, RT and G 0.156. No arm
learned SHIFT's dynamics in 4000 steps, so the comparison on SHIFT is between ways of being lost.

## 4. What this means for the questions asked

- *Can a model modify its own processing depending on the problem?* In this toy, yes for problems it can tell apart
  from its input: a priced gate shut both routes on STATIC sequences without loss. No, for a problem whose difference
  lies in whether a tool's model fits: the gate had no view of the tool's record, and it did not learn one.
- *Hybrid internal/external reasoning.* The exact tool dominated where it was right (HAW excess 0.019 vs the loop's
  1.326). Where it was wrong, the network leaned on it anyway, at a cost of about 0.08 nats per SHIFT position.
- The obvious next step is a gate that reads the tool's record: its surprise at each revealed state. That is a
  learned version of a posterior predictive check. It must be registered before it is run (ARC-04b).

## 5. Limits

- One toy world family, one model size (D = 64, L = 4), 4000 steps, 3 seeds. The loop had not become useful by
  then, so the loop-versus-tool comparison is a comparison with a weak loop.
- The gate's input (the shallow state) was a registered design choice. It made A4 close to untestable in practice. I
  did not foresee that at registration; I am reporting it now rather than re-scoring.
- "Route uses" counts loop links and tool calls equally. A real tool call and a real recurrent pass have different
  costs.
- The kind-routing bound in §3 is post hoc and uses information no model had.
- My priors were mine; the smoke runs disclosed in PREREG §7 had informed A1 and A2.

## 6. Note added after ARC-04b (2026-12-18)

ARC-04b (`../arc04b/RESULTS.md`) gave the gate the tool's record. The priced gate then learned to close on SHIFT once
the tool had been contradicted. That supports the visibility reading of A4 in §3.

It also showed that the suggestion at the end of §4 aims at the wrong positions:
- After a contradiction, every arm is equally lost with the tool on or off (about 1.80 nats).
- Before it, following the tool costs about 0.36 nats against about 0.02 with it off.

So the 6% kind-routing headroom in §3 lies almost entirely where no evidence of the tool's failure exists yet. A gate
that reads the record cannot reach it. The text above is unchanged.


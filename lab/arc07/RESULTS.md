# ARC-07: results

Registered in `PREREG.md` (commit ca342cf0) before any ARC-07 model was trained beyond the smoke run.

Run on 2026-12-19, CPU only. Files in `results/`:

- `eval7.json`: the frozen `eval7.py`'s output.
- `score7.json`: the frozen `score7.py` re-run on the committed `eval7.json`. It is identical to the output of the run
  itself (in `run7_log.txt`).
- `eval7_log.txt`.
- `train_logs/`: the six new models' curves.
- `killed_run1/`: the curves of the run a container restart killed.
- `DEVIATION_log.txt`.

## 1. Verdicts (means of three seeds; every seed gives the same verdict on every line)

| | expectation | prior | verdict | numbers |
|---|---|---|---|---|
| F1 | Scale does not replace the tool in distribution: TX ID ≤ 0.5 × P256 ID | 0.8 | **held** | 0.081 against 0.847 |
| F2 | Knowledge as data does not replace knowledge as mechanism: TX NOVEL_after ≤ 0.5 × P256G NOVEL_after | 0.7 | **held** | 0.108 against 1.824 |
| F3 | Scale helps the plain model: P256 ID ≤ 0.85 × P64 ID | 0.6 | **failed** | 0.847 against 0.846 |
| F4 | Outside the grammar the large plain model does less harm than TX: P256 OUT_after ≤ TX OUT_after − 0.5 | 0.8 | **held** | 1.829 against 3.689 |
| F5 | With self-knowledge the small system holds its own outside too: TXO OUT_after ≤ P256 OUT_after + 0.2 | 0.5 | **failed, by 0.011** | 2.040 against a bound of 2.029 |
| F6 | Overall: TXO combined < min(P256, P256G) combined | 0.75 | **held** | 0.325 against 0.943 and 0.947 |
| F7 | Cost: TXO's training and evaluation wall time each ≤ ⅓ of P256's | 0.9 | **held** | training 509 s against 3400 s; evaluation 22 s against 112 s |

## 2. The table

Excess NLL over the exact oracle, mean of three seeds. "after" is from t = 3, after the HAW family's first
contradiction. combined is the mean of ID, NOVEL and OUT.

| arm | parameters | ID | ID accuracy | NOVEL | NOVEL_after | OUT | OUT_after | TRI | combined | training (s) | evaluation (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P64 (plain) | 201,792 | 0.846 | 0.418 | 1.009 | 1.904 | 0.972 | 1.830 | 0.915 | 0.943 | 549\* | 19.3 |
| TX (small + repairing tool) | 202,368 | **0.081** | **0.774** | **0.128** | **0.108** | 1.292 | 3.689 | 0.911 | 0.500 | 508 | 22.2 |
| TXO (TX + one outside world in training) | 202,368 | 0.092 | 0.773 | 0.143 | 0.163 | **0.740** | 2.040 | **0.522** | **0.325** | 509 | 22.3 |
| P256 (plain, same data) | 3,166,464 | 0.847 | 0.415 | 1.010 | 1.903 | 0.973 | **1.829** | 0.916 | 0.943 | 3400 | 111.7 |
| P256G (plain, NEG and DBL in training) | 3,166,464 | 0.862 | 0.404 | 0.985 | 1.824 | 0.994 | 1.857 | 0.935 | 0.947 | 3184 | 111.5 |

\* P64's training time comes from an earlier run whose load was not recorded (PREREG §8). It is descriptive only.

The final training losses (EMA) were:

| | P64 | P256 | P256G | TX | TXO |
|---|---|---|---|---|---|
| final loss | 1.361–1.372 | 1.362–1.373 | 1.579–1.598 | 0.578–0.591 | 0.735–0.751 |

P256G's loss is on its own five-world stream. P256's curve was flat from step 600 (1.38–1.40) to step 4000 (1.36–1.37).

## 3. What happened

**Sixteen times the parameters bought nothing.** P256 and P64 are the same model as far as any metric here can tell.

| | P256 | P64 |
|---|---|---|
| ID | 0.847 | 0.846 |
| HAW | 1.333 | 1.330 |
| OUT_after | 1.829 | 1.830 |
| final training loss | 1.362–1.373 | 1.361–1.372 |

Both sit on the same plateau, which P256 reached by step 600 and never left. Neither plain model learned to infer the
hidden gain of the HAW world from its observations within 4000 steps. TX's tool does that inference exactly, and TX's
HAW excess is 0.0095, 140 times smaller.

F3 was this lab's guess that scale would help a little. It failed outright.

The registration's reading of a plateau stands: this testbed cannot say whether much longer training would get a
plain model off it. What it can say is this: at equal steps and equal data, a sixteen-fold larger plain model gained
nothing, at 6.7 times the training time.

**Knowledge as data did almost nothing either.** P256G saw NEG and DBL in training at 20% each. Its NOVEL_after moved
from 1.903 to 1.824. TX never saw those worlds and reaches 0.108, because its tool's grammar contains them. The same
knowledge, held as a mechanism the system can run, is worth 17 times more here than held as training data. In
distribution P256G is slightly worse than P256 (0.862 against 0.847), since part of its data was spent on worlds ID
does not contain.

**Outside the grammar the plain models are better, and they are better by being uninformed.**

| | OUT_after |
|---|---|
| P256 | 1.829 |
| P64 | 1.830 |
| TXO (learned limits) | 2.040 |
| TX | 3.689 |

F4 held: TX's misplaced confidence is far worse than having no tool. F5 failed by 0.011: learned limits brought the
small system to within 0.21 of the plain models outside, not within 0.2. The plain models' advantage there owes
nothing to scale, since P64 matches P256 to the third decimal. It is the advantage of a model with no belief to be
wrong about.

**Overall, and on cost, the small system wins by a wide margin.**

- Over ID, NOVEL and OUT: TXO 0.325, P256 0.943 and P256G 0.947 (F6).
- Training: 509 s against 3400 s. Evaluation: 22 s against 112 s. Both include the tool (F7).

## 4. The owner's question

The question was: could a smaller model with an enhanced cognitive architecture outperform a substantially larger
conventional model?

Here, yes, by an order of magnitude in distribution and on unseen worlds its tool covers, at a fifth to a seventh of
the cost. The larger model gained nothing from its size.

Outside the tool's competence the advantage stops. The small system learned to distrust its tool, but not enough to
match a model with no tool at all.

The owner also said: do not assume that a smaller model is necessarily less capable or less expensive. Here it was
neither less capable nor more expensive. The larger model was not more capable either.

## 5. Limits

- **Toy scale.** These are worlds mod 7 with exact oracles. P256 is "large" only against a 0.2M model.
- **One budget.** Every arm had 4000 steps. A plain model given far more steps, or a curriculum, might leave the
  plateau. That was not tested.
- **One kind of large model.** A deeper model, or one with a recurrent state, was not tried. ARC-01 to ARC-03 found
  that recirculation did not unlock HAW at D 64 either.
- **Wall time is not FLOPs.** P256's per-step cost reflects numpy on one core per process.
- **P64's training time is not comparable** (an earlier run, load not recorded).
- **Timing disturbances.** While P256 trained, short single-process development jobs ran at nice 19 on the fourth
  CPU, roughly 5 to 10 minutes in total. P256's per-200-step times were 0.79–0.87 s, against 0.81–0.84 s in quiet intervals.
  F7's margin (6.7× against a 3× threshold) is far larger than this.

## 6. Deviations (results/DEVIATION_log.txt)

1. **Run 1** was killed by a container restart at step 1000 of wave 1. No model was saved. Its curves are in
   `results/killed_run1/`. `run7.sh` was re-run unchanged.
2. **Run 2** trained wave 1 (P256 seeds 0–2) to completion. It was stopped by hand about 40 s into wave 2, so that wave
   2 and the evaluation would fit within the session's 2-hour limit on background jobs. `run7.sh` was re-run
   unchanged (run 3), and it skips models already present.
3. **Between runs 2 and 3** (00:48 to 01:04 UTC), an ARC-09 smoke job used the idle CPUs. Nothing of ARC-07 was
   running then.
4. **During wave 2**, ARC-09's check9.py ran once for 15 s at nice 19 on the fourth CPU. This affects only P256G's
   timing, which is descriptive.

No threshold, set or metric changed. Each model's training time is measured inside its own process, so the restarts
do not enter any reported time.

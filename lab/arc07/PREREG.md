# ARC-07: a small model with a repairing tool against a 16× larger plain transformer

Preregistration. Written, hashed and committed before any ARC-07 model is trained beyond a 20-step smoke run.
Append-only after commit.

## 1. Question

The owner's question: could a smaller model with an enhanced cognitive architecture outperform a substantially larger
conventional model? And: do not assume that a smaller model is necessarily less capable or less expensive.

This testbed can answer that at toy scale, with exact oracles and measured costs. Two systems are compared:

- **The small system** is ARC-05's TX: 0.20M parameters (D 64, L 4), reading the record of a self-repairing exact
  tool. ARC-06's best arm, BEST (fixed in §4), is the same system given knowledge of its own limits.
- **The large system** is a plain transformer of 3.17M parameters (D 256, L 4, 8 heads): 15.7 times the parameters,
  with no tool, no record and no loop.

The comparison is run under two conditions:

- **P256 (same data):** the large model is trained on exactly the batches TX saw (STATIC/HAW/SHIFT).
- **P256G (same knowledge):** the large model is trained on STATIC/HAW/SHIFT/NEG/DBL at 0.2 each. Every world the
  tool's grammar covers is then in its training data. This separates *knowledge as a mechanism*, in the small
  system's tool, from *knowledge as data*, in the large model's weights.

ARC-04's plain D 64 model (P64) gives the scale reference at the same width as the small system.

## 2. What is already known (disclosed)

- **P64:** ID mixture excess 0.846 (ARC-04).
- **TX:** ID 0.081 and NOVEL after-contradiction 0.11 (ARC-05). Its ARC-06 OUT results are in lab/arc06.
- **BEST:** its results are in lab/arc06.
- **Measured step times:** P256 0.71 s against TX 0.12 s, which includes the tool's 0.011 s. These were measured
  while three other trainings ran (scratch timing, not committed).
- **Smoke run:** 20-step models went through train7 and eval7 to check the code paths. No outcome of a trained P256
  or P256G exists.

## 3. Arms

| arm | params | data | source |
|---|---|---|---|
| P64 | 0.20M | STATIC/HAW/SHIFT | ARC-04 models, reused |
| TX | 0.20M + tool | STATIC/HAW/SHIFT | ARC-05 models, reused |
| BEST | 0.20M + tool | see §4 | ARC-06 models, reused |
| P256 | 3.17M | STATIC/HAW/SHIFT (TX's stream) | new, seeds 0–2 |
| P256G | 3.17M | STATIC/HAW/SHIFT/NEG/DBL at 0.2 each | new, seeds 0–2 |

The schedule and optimiser are those of ARC-01 to ARC-06: 4000 steps, batch 32, Adam lr 1e-3, 200 warm-up steps and
cosine decay to 0.1.

The large models get the same number of steps, so they see the same amount of data at about six times the compute.
This is generous to the large model. Their loss curves are reported, so that any undertraining is visible.

## 4. BEST

BEST is TXO: ARC-06's arm with the lowest combined score (0.3250 against TXRO 0.3287; lab/arc06/results/score6.json).
It is the same architecture as TX, trained with one outside world (TRI) at 10% of its stream.

## 5. Expectations (registered; p = this lab's prior)

The sets are ARC-06's (ID, NOVEL, OUT, TRI; same seeds). Metrics are means over seeds, as in score6.py.

| id | expectation | p |
|---|---|---|
| F1 | **Scale does not replace the tool in distribution:** TX ID ≤ 0.5 × P256 ID. | 0.8 |
| F2 | **Knowledge as data does not replace knowledge as mechanism:** TX NOVEL_after ≤ 0.5 × P256G NOVEL_after, although NEG and DBL are in P256G's training and never in TX's. | 0.7 |
| F3 | **Scale helps the plain model:** P256 ID ≤ 0.85 × P64 ID. | 0.6 |
| F4 | **Outside the grammar, the large plain model does less harm than TX:** P256 OUT_after ≤ TX OUT_after − 0.5. | 0.8 |
| F5 | **With self-knowledge, the small system holds its own outside too:** BEST OUT_after ≤ P256 OUT_after + 0.2. TXO's OUT_after is 2.040. The large plain model has nothing to infer there, so it should sit near uniform, as TS does (1.808). | 0.5 |
| F6 | **Overall:** BEST combined < min(P256 combined, P256G combined). | 0.75 |
| F7 | **Cost:** the small system's training wall time (tool included) ≤ 1/3 of P256's, and its evaluation wall time (network plus tool) ≤ 1/3 of P256's, summed over the four sets. | 0.9 |

Metrics, as in score7.py:

- ID, NOVEL and OUT are mixture excess.
- NOVEL_after averages NEG and DBL, after the first contradiction, from t = 3.
- OUT_after averages NEGOFF and QUAD.
- combined is the mean of ID, NOVEL and OUT.
- Training wall time is the last logged "sec" of each model's own log.
- Evaluation wall time is the sum over the four sets of the network's forward passes plus, for tool models, the tool's
  record computation.

Verdicts per seed are reported as a descriptive check.

How the outcomes will be read:

- **F1, F2 and F6 hold:** at this scale, architecture with explicit knowledge beats 16 times the parameters, with or
  without that knowledge as data.
- **F4 holds and F5 fails:** the small system's advantage stops at the edge of its tool's competence, even with
  learned limits.
- **F2 fails:** knowledge as data in a large model can match knowledge as mechanism in a small one.
- **F7 fails:** the small system is not cheaper once its tool is counted.

## 6. Evaluation

eval7.py uses ARC-06's four sets, rebuilt with the same seeds:

| set | seed |
|---|---|
| ID | 921 |
| NOVEL | 951 |
| OUT | 971 |
| TRI | 981 |

Each set is scored against its exact oracle, and eval7.py produces ARC-06's per-kind summary. For P256G, NEG and DBL
are training kinds; for every other arm they are unseen.

## 7. Run plan

Everything is CPU only: no external calls, no spending and no protected material.

1. Train P256 seeds 0–2 in parallel, three processes on four CPUs, the same load as ARC-06's training.
2. Train P256G seeds 0–2 in parallel.
3. Run a single evaluation process covering all 15 models.
4. Score.

The estimated time is about 100 minutes of training plus about 15 minutes of evaluation.

## 8. Cost caveats

- **The training times were measured under different loads.**
  - ARC-04's P64 models (550 s, logged) were trained in an earlier run whose load is not recorded, so they are
    descriptive only.
  - TX, TXO, P256 and P256G were all trained three at a time on this four-CPU machine.
- **Wall time on one CPU core of numpy is not FLOPs.** Both are reported: parameters as a size measure, wall times as
  a cost measure.
- **The tool's cost is counted in both training** (it runs inside every step) **and evaluation** (as tool_sec).

## 9. Deviation policy

- If a process is killed or crashes, the same frozen script is re-run and the deviation is disclosed.
- Thresholds, sets and metrics do not change after this commit.
- Post-hoc analyses are labelled post hoc, and their scripts are committed with written expectations before they run.

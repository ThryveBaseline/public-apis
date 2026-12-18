# ARC-06 results: a self-repairing system learns its limits from experience, not from seeing its own record

The preregistration is PREREG.md, committed in ba876bec before any training. The run followed run6.sh with no
deviations: three training waves, then one evaluation process.

- results/score6.json was re-computed from results/eval6.json with the frozen score6.py and is identical.
- FREEZE.sha256 checks 0 non-OK.

All figures are means over seeds 0–2 (excess NLL over the exact oracle).

## 1. Verdicts

All six registered expectations held, on every seed separately (score6.json, `per_seed_verdicts`).

| id | expectation | result | verdict |
|---|---|---|---|
| D1 | TXRO OUT_after ≤ 0.75 × TX | 2.096 vs 0.75 × 3.689 = 2.767 | held |
| D2 | TXRO OUT_after_c3p ≤ TS + 0.3 | 2.138 vs 1.945 + 0.3 = 2.245 | held |
| D3 | TXR OUT_after ≥ 0.9 × TX (visibility alone does not help) | 4.096 vs 3.320 | held |
| D4 | experience alone gives at least half of the gain | TXO gain 1.649 vs TXRO gain 1.593 | held |
| D5 | no cost inside the grammar | ID 0.0885 vs 0.0808 + 0.02; NOVEL_after 0.154 vs 0.108 + 0.10 | held |
| D6 | TXRO beats the one-line rule overall | combined 0.329 vs 0.370 | held |

## 2. The main table

| arm | ID | NOVEL | OUT | OUT_after | after, count 1 | after, count 2 | after, count ≥ 3 | combined |
|---|---|---|---|---|---|---|---|---|
| TS (never repairs) | 0.450 | 0.711 | 0.665 | 1.808 | 1.481 | 1.878 | 1.945 | 0.608 |
| TX (repairs, ARC-05) | 0.081 | 0.128 | 1.292 | 3.689 | 2.541 | 3.473 | 4.432 | 0.500 |
| TXR (count visible) | 0.080 | 0.128 | 1.427 | 4.096 | 2.499 | 3.796 | 5.126 | 0.545 |
| TXO (outside world experienced) | 0.092 | 0.143 | 0.740 | 2.040 | 1.889 | 2.079 | 2.101 | **0.325** |
| TXRO (both) | 0.089 | 0.139 | 0.758 | 2.096 | 1.926 | 2.186 | 2.138 | 0.329 |
| TX + rule3 (hand rule) | 0.083 | 0.129 | 0.899 | 2.510 | | | | 0.370 |
| TX + rule2 (descriptive) | 0.190 | 0.188 | 0.755 | 2.075 | | | | 0.377 |

Column notes:

- ID, NOVEL and OUT are mixture excess.
- OUT_after and the three count columns average NEGOFF and QUAD, from t = 3, after the HAW family's first
  contradiction.
- NOVEL_after (NEG and DBL):

  | TS | TX | TXR | TXO | TXRO |
  |---|---|---|---|---|
  | 1.886 | 0.108 | 0.108 | 0.163 | 0.154 |

- SHIFT after a contradiction (ID set):

  | TS | TX | TXR | TXO | TXRO |
  |---|---|---|---|---|
  | 1.799 | 0.215 | 0.212 | 0.258 | 0.242 |

## 3. What this shows

**Experience is what teaches a repairing system its limits.**
- One outside world in training (TRI, 10% of the stream) removed most of the harm on two outside worlds the system
  never saw.
- TX's excess over the never-repair system on OUT_after was +1.88. TXO's is +0.23, so 88% of the harm is gone.
- TXO keeps 97% of TX's in-grammar gain on ID, and about 97% on NOVEL_after. The share is computed against TS.
- At count ≥ 3, where the evidence that the grammar has failed is decisive, TXO is within 0.16 of TS.

**Seeing the record without the experience made things worse.**
- TXR had the explicit count and TX's exact training stream. Its after-contradiction excess outside the grammar rose
  from 3.69 to 4.10, and at count ≥ 3 from 4.43 to 5.13.
- In training, repeated repairs inside the grammar end with the tool right, so a higher count can only have meant
  "keep trusting". Visibility gave the network a variable to which its experience attached the wrong meaning.

**The explicit count added nothing once experience was present.**
- TXO slightly beat TXRO on OUT (2.040 vs 2.096) and on the combined score (0.325 vs 0.329).
- The surprise column already marks every failed repair with the value 1.
- Experience is necessary and, here, sufficient.

**Learning beat the fixed rule overall, but not everywhere.**
- The one-line rule "uniform from the third contradiction" was nearly free inside the grammar but left OUT_after at
  2.51.
- The rule at 2 (descriptive) got OUT_after to 2.075, as good as the learned arms. It cost 0.11 on ID and 0.18 on
  NOVEL_after, because a second contradiction is common inside the grammar (26% of SHIFT's after positions).
- The learned systems found a trade-off that neither fixed threshold reaches. They hedge from the first
  contradiction, are close to uniform once the count is decisive, and stay confident where the grammar holds.

**What changed is calibration, not prediction.** Accuracy is the same in every repairing arm:

| set | accuracy |
|---|---|
| ID | 0.773–0.774 |
| NOVEL | 0.762–0.763 |
| OUT | 0.492–0.493 |

The gain is entirely in how much the system believes its tool. Outside the grammar there is nothing better to
believe: the arms learned to stop being confidently wrong; they did not learn the outside worlds.

## 4. Post-hoc test on worlds of a different form (posthoc/far6.py, committed in cbc7aab3 before its run)

TRI, NEGOFF and QUAD are all affine. They differ from the grammar only in a multiplier or a composition. The FAR set
(seed 991) uses two worlds of another form:

- **SQR** (nonlinear): x_t = a x_{t−1}² + u_t;
- **FIB** (second order): x_t = x_{t−1} + a x_{t−2} + u_t.

It is scored against an exact oracle written for that mixture. Before any model was run, world statistics (no
model) gave a count-≥-3 share of 45–47% of after positions, as on OUT.

| arm | FAR mixture | FAR_after | FAR_after, count ≥ 3 |
|---|---|---|---|
| TS | 0.675 | 1.863 | 1.960 |
| TX | 1.278 | 3.756 | 4.391 |
| TXR | 1.416 | 4.187 | 5.131 |
| TXO | 0.747 | 2.097 | 2.111 |
| TXRO | 0.767 | 2.159 | 2.163 |
| TX + rule3 | 0.917 | 2.623 | |

All three expectations written before the run held:

| id | expectation | result | verdict |
|---|---|---|---|
| G1 | TXO and TXRO ≤ 0.75 × TX | 2.10 / 2.16 vs 2.82 | held |
| G2 | TXO count ≥ 3 ≤ TS + 0.3 | 2.11 vs 2.26 | held |
| G3 | TXR ≥ 0.9 × TX | 4.19 vs 3.38 | held |

The limits learned from one affine outside world transferred to a nonlinear world and a second-order world.

## 5. Limits

- **The scale is a toy:** a 4-layer, 64-wide model, 4000 steps, mod-7 worlds, a four-family grammar, and three seeds.
- **The outside training world is one world at 10%.** How the benefit varies with that share, and with the number of
  outside worlds, is not measured.
- **The tool's track record is informative here by construction.** Its probabilities are 0 or at least 1/252, so a
  failed repair is unmistakable. A noisy tool would blur the count and probably the lesson.
- **The thresholds were set after ARC-05's post-hoc results on TRI and NEGOFF were known** (disclosed in PREREG §9).
  The OUT set used a new seed and one new kind; FAR used new kinds and a new seed, after scoring.
- **The FAR test is post hoc.** It is labelled as such and was committed with its expectations before it ran.

## 6. Files

| file | content |
|---|---|
| results/eval6.json | per model, set, kind and count bin, with rule3/rule2 |
| results/score6.json | registered metrics and verdicts (overall and per seed) |
| results/run6_log.txt, eval6_log.txt | run and evaluation logs |
| results/train_logs/*.jsonl | training logs |
| results/check6.json | pre-run checks |
| posthoc/far6.py, posthoc/far6.json | FAR test |

Models are kept outside the repository, with the hashes of the reused ones in MODELS.sha256.

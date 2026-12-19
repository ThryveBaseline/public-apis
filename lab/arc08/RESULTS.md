# ARC-08: results

Registered in `PREREG.md` (commit 2dd7a6ea) before any ARC-08 model was trained beyond the smoke run.

Run on 2026-12-19, 02:11:44–02:36:09 UTC, CPU only, by the frozen `run8.sh`. Files in `results/`:

- `check8.json`: the frozen `check8.py`'s output (committed with the registration).
- `eval8.json`: the frozen `eval8.py`'s output.
- `score8.json`: the frozen `score8.py` re-run on the committed `eval8.json`. It is identical to the output of the run
  itself (in `run8_log.txt`, from line 8).
- `eval8_log.txt`, `run8_log.txt`.
- `train_logs/`: the six new models' curves (LX0 and LXS, seeds 0–2).

## 1. Verdicts (means of three seeds; every seed gives the same verdict on every line)

| | expectation | prior | verdict | numbers |
|---|---|---|---|---|
| H1 | Growth covers what lies beyond the grammar: LX0 OUT_after ≤ 0.5 × TXO OUT_after | 0.75 | **failed** | 1.149 against a bound of 1.020 |
| H2 | No in-grammar cost: LX0 ID ≤ TX ID + 0.01 and LX0 NOVEL_after ≤ TX NOVEL_after + 0.02 | 0.75 | **held** | ID 0.043 against 0.081; NOVEL_after 0.069 against 0.108 |
| H3 | A grown tool without learned limits is blind beyond its new space: LX0 FIB_after ≥ TS FIB_after + 0.5 | 0.7 | **held** (see §4: the reason written for it was wrong) | 3.924 against 1.767 |
| H4 | One world beyond the grown space teaches the limit again: LXS FIB_after ≤ TS FIB_after + 0.3 | 0.55 | **failed** | 2.126 against a bound of 2.067 |
| H5 | That lesson costs little where growth works: LXS OUT_after ≤ LX0 OUT_after + 0.15 and LXS ID ≤ LX0 ID + 0.02 | 0.55 | **failed** on its first half | OUT_after 1.530 against a bound of 1.299; ID 0.061 against 0.063 |
| H6 | Overall: LXS combined < TXO combined | 0.8 | **held** | 0.384 against 0.440 |
| H7 | Compute: LAZY's mean hypothesis-steps ≤ 0.6 × FULL's | known | recorded | 20,219 against 42,336 (0.48) |

Three of six tested expectations held. The two that failed on growth itself (H1, H5) failed for a reason the table
below makes plain: almost all the remaining error sits in the positions *before* the tool grows, and in one arm's
learned distrust of a grown tool that is in fact right.

## 2. The table

Excess NLL over the exact oracle, mean of three seeds. "after" is from t = 3, after the HAW family's first
contradiction. "grown" restricts "after" to positions where the LAZY tool has grown (a property of the sequence, the
same split for every model). combined is the mean of ID, NOVEL, OUT and FAR.

| arm | ID | NOVEL | OUT | FAR | NOVEL_after | OUT_after | OUT_after_grown | TRI_after | FIB_after | SQR_after | combined |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TS (HAW tool) | 0.450 | 0.711 | 0.665 | **0.716** | 1.886 | 1.808 | 1.919 | 1.907 | **1.767** | 1.946 | 0.635 |
| TX (greedy repair) | 0.081 | 0.128 | 1.292 | 1.343 | 0.108 | 3.689 | 4.016 | 3.687 | 3.600 | 3.837 | 0.711 |
| TXO (repair + TRI experience) | 0.092 | 0.143 | 0.740 | 0.784 | 0.163 | 2.040 | 2.075 | 1.985 | 1.986 | 2.148 | 0.440 |
| LX0 (LAZY) | **0.043** | **0.058** | **0.522** | 1.500 | **0.069** | **1.149** | **0.103** | **1.213** | 3.924 | 3.947 | 0.531 |
| LXS (LAZY + SQR experience) | 0.061 | 0.077 | 0.595 | 0.802 | 0.093 | 1.530 | 1.288 | 1.606 | 2.126 | 2.004 | **0.384** |

Seed spread is small for every arm but LXS. LX0's NEGOFF_after over seeds was 1.057, 1.074, 1.084; LXS's was 1.405,
1.593, 1.384.

The tool alone, with 2% uniform mixed in (eval8's model-free summary):

| tool | ID | NOVEL | OUT | TRI | FAR |
|---|---|---|---|---|---|
| LAZY | 0.130 | 0.088 | 0.433 | 0.397 | 1.219 |
| greedy repair | 0.259 | 0.323 | 1.529 | 1.104 | 1.577 |

The LAZY tool grew on 0% of ID and NOVEL sequences, 49% of OUT, 32% of TRI and 50% of FAR, as the smoke run had shown.

Training (final loss EMA, wall time): LX0 0.543–0.555, 501–528 s; LXS 0.722–0.733, 527–540 s. The share of
training sequences on which the tool had grown (EMA) was **0.000** for every LX0 seed and 0.105–0.110 for LXS.

## 3. What happened

The split by growth (read straight from `eval8.json`, means of three seeds; descriptive):

| | NEGOFF before growth | NEGOFF after growth | QUAD before | QUAD after | SQR before | SQR after | FIB before | FIB after |
|---|---|---|---|---|---|---|---|---|
| TS | 1.056 | 1.900 | 1.623 | 1.937 | 1.814 | 1.972 | 1.187 | 1.906 |
| TXO | 1.604 | 2.046 | 2.187 | 2.104 | 2.387 | 2.100 | 1.677 | 2.060 |
| LX0 | 5.193 | **0.088** | 6.056 | **0.119** | 6.098 | 3.518 | 5.210 | 3.616 |
| LXS | 2.264 | 1.269 | 2.876 | 1.307 | 2.830 | 1.839 | 2.275 | 2.090 |
| LAZY tool alone | 3.375 | 0.102 | 4.062 | 0.133 | 4.227 | 2.867 | 3.444 | 2.874 |

(About 81–83% of "after" positions in these worlds lie after growth.)

**Growth works.** Once the tool has grown, LX0 is within 0.09–0.12 nats of the exact oracle on affine worlds it has
never seen, slightly better than the tool alone and 20 times better than TXO there. In distribution and on novel
in-grammar worlds it halves greedy repair's error (ID 0.043 against 0.081). Where the grammar suffices, growth never
happens and costs nothing.

**The wait for refutation is where H1 was lost.** Before the tool grows, its four-family average is being knocked
down family by family. On a quarter of those positions it gives the true next state zero probability (check8). LX0
trusts it there completely and pays 5–6 nats a position, more than the tool alone with its 2% floor. Those positions
are under a fifth of "after", and they are enough to put LX0's OUT_after at 1.149, above the 1.020 bound, even though
LX0 is near-perfect on the other four-fifths.

**LX0 never saw its tool fail.** Its training stream (STATIC, HAW, SHIFT) lies entirely inside the grammar, so the
tool never grew and was never wrong in a way that mattered. LX0 learned to copy it. That gives near-oracle error
wherever the tool is right, and 3.5–6 nats wherever it is not: before growth, and beyond AFF.

**One world beyond the grown space taught distrust of growth itself.** LXS's only experience of growth was SQR, where
AFF is wrong. It learned that a grown tool is unreliable, and applied that to affine worlds where the grown tool is
exactly right: OUT_after_grown 1.288 against LX0's 0.103. That is H5's failure. It did buy LXS calibration
everywhere else: FAR 0.802 against LX0's 1.500, and the best combined score of any arm (0.384, H6). It did not buy
enough on FIB, the unseen non-affine world (2.126 against the 2.067 bound, H4).

## 4. A correction to the registration's reasoning

H3's rationale in PREREG §6 says LX0 "has only ever seen the tool's contradictions end in growth, then success". That
is wrong. LX0's training stream never makes the tool grow (grown EMA 0.000 in all three logs; check8.json's
`3_in_grammar_grown` = 0 already showed that in-grammar sequences never grow). H3 held, and the threshold and metric
are unchanged, but the mechanism is the simpler one in §3: LX0 had never seen its tool wrong at all. PREREG.md is not
edited.

## 5. What this says about the research question

The owner asked whether an AI could change its own cognitive architecture depending on the problem. ARC-08 is a tool
that does exactly that, growing its hypothesis space from 54 laws to 252 only on refutation. The result has three parts:

1. **The growth itself is close to ideal.** It reaches near-oracle error on unseen affine worlds, at about half the
   compute of always running the large space.
2. **The learned trust around it is the weak point.** A network that has only seen the tool right copies it blindly.
   A network that has only seen growth fail distrusts growth even where it succeeds. Neither arm saw both outcomes of
   growth in training. An arm that does (growth succeeding on TRI, failing on SQR) is the obvious next test. It was
   not registered here.
3. **The wait before growth is a real cost.** A tool that grows only when every family is dead spends several positions
   confidently wrong. ARC-09 tests a different answer to the same problem: weigh several configurations by their
   record from the first position, instead of waiting for refutation.

## 6. Disclosures and deviations

- **TX's and TXO's numbers on these sets were known before this run.** ARC-09's smoke run (00:48–01:03 UTC, after this
  registration at 00:01 and before this run at 02:11) evaluated the reused TX and TXO models on the same five sets
  (seeds 921, 951, 971, 981, 993). Every threshold here was fixed at registration, before that. H1 and H6 compare
  against TXO; TXO's OUT_after was already known from ARC-06 (§9 of the PREREG), and its combined score became known
  then. No LX0 or LXS output on these sets existed before this run.
- No hypothesis depends on wall time. In the run's first two minutes, while LX0 was training, this lab copied
  ARC-07's results, re-ran ARC-07's short scoring script on them and committed them. Nothing else ran.
- There were no crashes, restarts or re-runs.

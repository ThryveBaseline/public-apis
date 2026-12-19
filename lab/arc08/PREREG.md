# ARC-08: a tool that grows its own hypothesis space only when the problem demands it

Preregistration. Written, hashed and committed before any ARC-08 model is trained beyond a smoke run (3–40 steps).
Append-only after commit.

## 1. Question

ARC-05 and ARC-06 used a *repairing* tool. It keeps four families of laws (HAW, OFFSET, NEG, DBL). When the active
family is contradicted, it switches greedily to the best-scoring one. ARC-06 taught the network when that grammar
has run out. Outside the grammar, the best it could do was stop believing the tool.

ARC-08 asks for more. The system should *grow* its hypothesis space when it is refuted, and still know its limits
beyond the grown space. This is a direct case of the owner's question: could an AI change its own cognitive
architecture depending on the problem it is solving?

The **LAZY tool** (tasks8.lazy_tool) works as follows:

1. It does Bayesian model averaging over the four grammar families, with equal prior, exact posteriors and no
   restarts.
2. When every one of the four has been contradicted, it grows. From that position on it publishes the exact
   posterior predictive of AFF, the family of all affine laws x' = a x + m u + c, computed over the whole history.
   AFF has 252 parameter rows, against 54 in the grammar.
3. AFF is computed only for sequences that grow. On worlds the grammar covers, the tool costs what the grammar costs.
4. Beyond AFF (nonlinear or second-order worlds), AFF is contradicted too. It then restarts at the revealed state, as
   ARC-04's tool does.

## 2. Tool-level design statistics (no model; computed before this file; scratch code, fresh seeds 11–15)

Excess NLL over the exact oracle of each tool's own predictive, mixed with 2% uniform, on 1000 × 24 sequences per
set:

| tool | ID | NOVEL | OUT | TRI | FAR | hypothesis-steps per sequence |
|---|---|---|---|---|---|---|
| G0: ARC-05's greedy repair | 0.252 | 0.319 | 1.517 | 1.173 | 1.565 | 9,072 |
| GROW: greedy, then AFF after 3 contradictions | 0.253 | 0.319 | 0.942 | 0.748 | 1.404 | 9.1k–27k |
| FULL: AFF from the start | 0.252 | 0.307 | 0.257 | 0.320 | 1.156 | 42,336 |
| BAYES: averaging over grammar + AFF, prior 0.9 / 0.1 | 0.135 | 0.092 | 0.301 | 0.316 | 1.189 | 51,408 |
| BAYES, prior 0.99 / 0.01 | 0.130 | 0.083 | 0.386 | 0.375 | 1.274 | 51,408 |
| **LAZY** | **0.129** | **0.082** | 0.426 | 0.404 | 1.191 | 9,072 (ID, NOVEL); 23k–30k (OUT, TRI, FAR) |

Two things were learned before any model existed.

- **ARC-05's greedy repair was a weak heuristic.** Switching to the single best-scoring family discards evidence.
  Bayesian averaging over the same four families halves the in-distribution excess (0.25 → 0.13) at the same
  compute.
- **Lazy growth matches near-full Bayesian averaging at the grammar's compute.** It grows on none of the worlds the
  grammar covers. check8.py measured growth on 97–99% of affine worlds outside the grammar and on SQR and FIB.
  Its cost on OUT is the wait for refutation: before growth, it gives the truth probability 0 on 25% of positions
  of the outside affine worlds (check8.py).

## 3. Worlds

Worlds are mod 7, with tokens (u_t, o_{t−1}).

- **Kinds 0–7:** as in ARC-06, all affine:

  | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---|---|---|---|---|---|---|
  | STATIC | HAW | SHIFT | NEG | DBL | TRI | NEGOFF | QUAD |

  Kinds 0–4 lie in the grammar; kinds 5–7 lie in AFF but not in the grammar.
- **SQR (8):** a x² + u.
- **FIB (9):** x_{t−1} + a x_{t−2} + u.

Neither SQR nor FIB is affine, so both lie beyond AFF. tasks8.oracle8 is the exact predictive for any mixture of
these kinds. It equals oracle4 and oracle5 to within 1e−15 (check8.py).

## 4. Arms

All arms are ARC-06's model: ARC-04b's TS with a width-2 record (surprise, revealed), D 64, L 4, with ARC-05/06's
schedule.

| arm | tool | training stream | source |
|---|---|---|---|
| TS | ARC-04's HAW tool | STATIC/HAW/SHIFT | ARC-04b, reused |
| TX | greedy repair (G0) | STATIC/HAW/SHIFT | ARC-05, reused |
| TXO | greedy repair (G0) | + TRI at 10% | ARC-06, reused |
| LX0 | LAZY | STATIC/HAW/SHIFT (TX's exact batches) | new, seeds 0–2 |
| LXS | LAZY | STATIC/HAW/SHIFT/SQR at 0.3/0.3/0.3/0.1 | new, seeds 0–2 |

In LXS, SQR is the one world beyond the grown space that the arm experiences in training, the counterpart of TRI
for TXO.

## 5. Sets (eval8.py; 2000 × 24, p_obs 0.35)

- **ID, NOVEL, OUT, TRI:** ARC-06's sets, rebuilt identically (seeds 921, 951, 971, 981).
- **FAR:** STATIC, HAW, SQR, FIB, seed 993 (new). FIB is in no arm's training. SQR is in LXS's training, so it is
  descriptive for LXS.

Splits:

- **after:** positions from t = 3 after the HAW family's first contradiction.
- **after_grown / after_pregrowth:** after positions where the LAZY tool has or has not grown. This is a property of
  the sequence, and the same split is used for every model.

## 6. Expectations (registered; p = this lab's prior)

Metrics are 3-seed means:

- **OUT_after:** NEGOFF and QUAD;
- **NOVEL_after:** NEG and DBL;
- **FIB_after:** FIB in the FAR set;
- **combined:** the mean mixture excess over ID, NOVEL, OUT and FAR.

| id | expectation | p |
|---|---|---|
| H1 | **Growth covers what lies beyond the grammar:** LX0 OUT_after ≤ 0.5 × TXO OUT_after (TXO knows only to distrust). | 0.75 |
| H2 | **No in-grammar cost:** LX0 ID ≤ TX ID + 0.01, and LX0 NOVEL_after ≤ TX NOVEL_after + 0.02. | 0.75 |
| H3 | **A grown tool without learned limits is blind beyond its new space:** LX0 FIB_after ≥ TS FIB_after + 0.5. LX0 has only ever seen the tool's contradictions end in growth, then success. | 0.7 |
| H4 | **One world beyond the grown space teaches the limit again:** LXS FIB_after ≤ TS FIB_after + 0.3. | 0.55 |
| H5 | **That lesson costs little where growth works:** LXS OUT_after ≤ LX0 OUT_after + 0.15, and LXS ID ≤ LX0 ID + 0.02. At the moment of growth, an affine outside world and SQR look alike, so some hedging is expected. | 0.55 |
| H6 | **Overall:** LXS combined < TXO combined. | 0.8 |
| H7 | **Compute:** the LAZY tool's mean hypothesis-steps per sequence over the five sets ≤ 0.6 × FULL's (42,336). This is a deterministic property of the tool and the sets, and the smoke run already showed it (§9). It is recorded, not tested. | known |

How the outcomes will be read:

- **H1, H2, H4 and H6 hold:** a system that grows its hypothesis space on refutation, and has learned where even the
  grown space ends, beats both the system that can only repair and the one that can only distrust. It does so at
  the small grammar's compute wherever the small grammar suffices.
- **H3 holds and H4 fails:** growth makes the system more brittle beyond the grown space, and one example does not
  teach the new limit.

## 7. Prior art (context)

- **Bayesian model averaging** (Hoeting et al. 1999).
- **Model expansion when criticism fails:** Box (1980); Gelman et al., *Bayesian Data Analysis*, model checking and
  continuous model expansion.
- **Where hypotheses come from, and bounded-rational hypothesis generation:** Dasgupta, Schulz and Gershman (2017).
- **Growing a hypothesis language from data:** DreamCoder (Ellis et al. 2021), library learning.
- **Equation discovery:** BACON (Langley et al. 1987).

This testbed adds something narrow: a lazily grown hypothesis space whose growth is triggered by exact refutation,
measured against exact oracles and against a learned trust layer, with compute counted.

## 8. Run plan

1. check8.py, output in results/check8.json.
2. Training: LX0 seeds 0–2 in parallel, then LXS seeds 0–2 in parallel, three processes at a time. ARC-08 training
   starts only after ARC-07's run has finished, so as not to disturb ARC-07's wall-time measurements.
3. A single evaluation process covering all 15 models.
4. Scoring.

The whole run is CPU only, with no external calls, no spending and no protected material.

## 9. Disclosures

- The §2 statistics were computed with scratch implementations of the tools. G0 is tasks5.tool5 itself; the LAZY
  statistic came from a scratch version of the same algorithm. check8.py checks the committed LAZY tool's
  properties. Its exact numbers are reported again by eval8.py's tool-only summary on the evaluation sets.
- TXO's ARC-06 results (OUT_after 2.040; ID 0.092) and ARC-06's post-hoc FAR results were known when the thresholds
  were set.
- A smoke run sent 3–40-step models through train8, eval8 and score8 to check the code paths. Its tool-only output on
  the evaluation sets was seen before this file was hashed. That output is model-free:
  - the LAZY tool grows on 0% of ID and NOVEL, 49% of OUT, 32% of TRI and 50% of FAR sequences;
  - it costs a mean of 20,219 hypothesis-steps per sequence, 0.48 × FULL's.

  H7 is therefore not a test. No trained model's output on these sets exists.

## 10. Deviation policy

- If a process is killed or crashes, the same frozen script is re-run and the deviation is disclosed.
- Thresholds, sets and metrics do not change after this commit.
- Post-hoc analyses are labelled post hoc, and their scripts are committed with written expectations before they run.

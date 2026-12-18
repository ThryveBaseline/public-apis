# ARC-05 — A tool that repairs itself when contradicted, and whether learned trust in it transfers to unseen worlds

Registered 2026-12-18, after ARC-04b's results (lab/arc04b/RESULTS.md, commit de3eedce), and before any ARC-05 model
is trained beyond the smoke run disclosed in §7. Append-only after commit. This belongs to the Architectural
Intelligence direction (owner, 2026-12-18), and is the ORGANON-applications lane: ORGANON's loop of an
insufficiency detector plus an operator grammar, placed inside a model's tool route.

## 1. Why

ARC-04b found that a gate can learn to drop a tool once its record shows the tool is wrong. It also found that doing
so saves almost nothing. After a contradiction, every arm is equally lost with the tool on or off (about 1.80 nats
from t = 3 on), because no route models the world the tool got wrong. The lever left is to develop a mechanism, not
to select one.

ARC-05 gives the tool that lever. On contradiction, the tool repairs its own model by choosing an edit from a small
grammar. The network itself is unchanged.

Two questions follow:

1. Does a repairing tool remove the after-contradiction loss in the world it was trained on?
2. **The main question.** A network trained only on STATIC, HAW and SHIFT learns how far to trust the tool from the
   tool's record. Does that trust transfer to two worlds it has never seen, NEG and DBL? The grammar contains edits for
   both, but the network has never seen them used. If the network learned "trust the tool when its recent record is
   good", it should transfer. If it learned something tied to SHIFT's patterns, it should not.

## 2. Worlds and the tool (`tasks5.py`)

The training worlds are ARC-04's STATIC/HAW/SHIFT mixture (tasks4.mix3, unchanged). There are two new kinds, used
only in testing:
- NEG: x_t = a·x_{t−1} − u_t (mod 7);
- DBL: x_t = a·x_{t−1} + 2u_t (mod 7).

`oracle5` is the exact predictive under any of these mixtures, computed by enumeration.

**The repairing tool.** It runs one exact filter per family in its grammar:
- HAW: x' = a x + u
- OFFSET: x' = a x + u + c
- NEG: x' = a x − u
- DBL: x' = a x + 2u

It publishes the predictive of one *active* family, starting with HAW. Each family keeps a score: the sum, over
revealed states, of log(p(o) + 1e−3). When a revealed state contradicts the active family, the tool switches to the
best-scoring family. A contradicted family restarts at the revealed state, as ARC-04's tool does.

The tool commits to one family at a time; it does not average over families. Before a contradiction it is exactly as
overconfident as ARC-04's tool.

Development facts (1500 sequences, seeds 7 and 8):
- `oracle5` restricted to STATIC/HAW/SHIFT equals `tasks4.oracle4` to within 1e−15.
- The tool with grammar (HAW) equals ARC-04's tool exactly. Its record equals ARC-04b's exactly.
- After the first contradiction, the full grammar's active family is the true one on 92.7% of SHIFT positions, 97.1%
  of NEG positions and 95.5% of DBL positions (t ≥ 3).

## 3. Arms

| arm | model | tool in training | tool in testing |
|---|---|---|---|
| TS | ARC-04b's TS models (tool always on, no loop, record in context): seeds 0–2, reused and pinned by hash in `TS_MODELS.sha256` | ARC-04's HAW tool | ARC-04's HAW tool |
| TX | the same architecture and training stream (`train5.py`); only the tool differs | repairing tool | repairing tool |
| TS+repair | TS's models | ARC-04's HAW tool | repairing tool. Descriptive only: is a policy learned with a non-repairing tool usable with a repairing one? |

The seeds are 0, 1 and 2. Training uses ARC-01's schedule, 4000 steps, and the same training stream as TS (40000 +
seed). The training mixture has no NEG or DBL.

## 4. Evaluation (`eval5.py`)

There are two test sets:
- ID: ARC-04's set (seed 921), scored against oracle4.
- NOVEL: STATIC, HAW, NEG and DBL at ¼ each, 2000 × 24, p_obs 0.35, seed 951. It is scored against oracle5 for that
  mixture.

For each model and set the evaluator reports excess NLL and accuracy, by kind and over the mixture. For SHIFT, NEG and
DBL it also reports excess from t = 3 on, split into *before* and *after* the first contradiction of the HAW family.
(That contradiction is ARC-04's flag, and is the same for both tools.)

It reports the same with the tool forced off. It also reports each tool's own predictive with no network at all
("tool only"), and how often the repaired tool's active family is the true one.

## 5. Expectations (my priors), scored by `score5.py`

All values are means over 3 seeds. "After" means after the first contradiction, from t = 3 on. For NOVEL, the
after-value is the mean of NEG's and DBL's.

- **C1** (repair works where it was trained): on ID, TX's SHIFT-after excess ≤ ½ × TS's. p = 0.85.
- **C2** (primary; trust transfers to unseen worlds): on NOVEL, TX's after excess ≤ ½ × TS's. p = 0.5.
- **C3** (repair cannot fix what happens before the evidence): on ID, TX's SHIFT-before excess ≥ 0.8 × TS's.
  p = 0.75.
- **C4** (no harm where the tool was already right): on ID, TX's HAW excess ≤ TS's + 0.01. p = 0.8.
- **C5**: on ID, TX's mixture excess ≤ ½ × TS's. p = 0.7.
- **C6** (the network adds something beyond the repaired tool on unseen worlds): on NOVEL, TX's after excess is below
  the repairing tool's own after excess. p = 0.6. The tool commits to one family and can give the truth probability
  0 when it has committed to the wrong one.

**Reading rules.**
- C1 and C5 say whether developing a mechanism breaks the ceiling that selecting one could not (ARC-04b).
- If C2 holds, the network's trust policy is about the tool's record, not about the world it was trained in: a
  learned, general "trust the repaired tool when its record is good".
- If C2 fails while C1 holds, the trust learned is specific to the training world, and a repairing tool alone does
  not transfer.
- C3 is the control on ARC-04b's diagnosis. Repair acts after the evidence, so the loss before the evidence should
  remain.

## 6. Prior art (citations can only acquit)

- **ORGANON (this lab, ORGANON-01 and ORGANON-02):** an insufficiency detector plus operator grammar for model repair.
  ARC-05 puts a fixed, tiny version of that loop inside a network's tool route.
- **Model revision on surprise:** Bayesian model comparison and switching of a committed model on evidence (e.g.
  Kass & Raftery 1995, Bayes factors). Change detection and model switching (Page 1954, CUSUM).
- **Program and model repair by edit search:** automated program repair (Le Goues et al. 2012, GenProg) and
  equation-discovery grammars (Langley et al. 1987, BACON). Here the grammar is fixed and tiny; nothing is discovered
  beyond choosing one of four families.
- **Learned reliance on an expert or tool:** learning to defer (Madras, Pitassi & Zemel 2018; Mozannar & Sontag
  2020). Those papers train and test on the same distribution. I do not know of a direct precedent for testing whether
  learned reliance transfers to worlds whose repairs were never seen. That is a statement about my search, not a claim
  of novelty.

None of this is claimed as new. What is measured is whether a network's learned trust in a self-repairing tool
transfers to worlds whose repairs it has never seen.

## 7. Development disclosed before registration

The development checks are in §2. The ARC-04b TS model hashes were recorded before registration.

I ran a 200-step smoke training of TX (seed 0) and evaluated it together with ARC-04b's TS_s0 under the "+repair"
name. This tested the code path only. I checked the exit codes and output keys and did not read any numbers from that
run, including its tool-only numbers.

I also ran `score5.py` once on a dummy file built from that smoke output, to test its code path. I read only the names
of its verdicts.

## 8. Run plan (`run5.sh`)

Three lanes train TX seeds 0–2 (4000 steps each). Then one evaluation process runs all nine model entries, followed by
`score5.py`. Models and logs stay outside the repository; ARC-04b's TS models are checked against their hashes first.
CPU only, nice 19, no paid calls, no protected data.

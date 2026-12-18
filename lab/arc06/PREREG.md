# ARC-06: can a self-repairing system learn when its repair space has run out?

Preregistration. Written, hashed and committed before any ARC-06 model is trained beyond the 30-step smoke run (§9).
Append-only after commit.

## 1. Question

ARC-05 gave a network a tool that repairs itself. When a revealed state contradicts the tool's active model, the tool
switches to the best-scoring family in a small edit grammar (HAW, OFFSET, NEG, DBL). The network (TX) learned to
trust the repaired tool. The trust transferred to in-grammar worlds it had never seen: after-contradiction excess on
NEG and DBL fell from 1.89 to about 0.11.

ARC-05's post-hoc test (committed before it ran) found the failure that this creates. Outside the grammar, no edit
fits. The tool keeps repairing and keeps being wrong, and TX keeps trusting it. TX's after-contradiction excess on
TRI and NEGOFF was 3.67, against 1.81 for the system that never repairs (TS). Self-repair without self-knowledge did
harm.

ARC-06 asks whether the system can learn when its repair space has run out. It does so without being told which
worlds are outside the grammar. There are two candidate levers:

- **Visibility (R):** the record gains a third column, the count of failed repairs so far.
- **Experience (O):** training includes one outside world (TRI) at 10%.

Each lever can be present or absent, giving a 2×2. The test uses outside worlds that no arm has seen (NEGOFF,
QUAD), so an arm cannot pass by learning a particular outside world.

## 2. Why the count could work (design statistics, no model)

Here "count" means: at each position, how many revealed states so far were given probability 0 by the family that
was active when they were predicted. The first such state is the HAW family's contradiction. Every later one is a
failed repair. These shares were computed on 2000 × 24 sequences per set, drawn with seed 5, with no model involved.
They were computed before any threshold below was set.

| world (after-contradiction positions) | count 1 | count 2 | count ≥ 3 |
|---|---|---|---|
| SHIFT (in grammar, in training) | 0.74 | 0.26 | 0.01 |
| NEG (in grammar, unseen) | 0.93 | 0.07 | 0.00 |
| DBL (in grammar, unseen) | 0.87 | 0.13 | 0.00 |
| TRI (outside; training for O arms) | 0.26 | 0.29 | 0.45 |
| NEGOFF (outside, test only) | 0.24 | 0.29 | 0.47 |
| QUAD (outside, test only) | 0.26 | 0.27 | 0.47 |

A count of 3 or more almost never happens inside the grammar and covers about half of the after positions outside
it. A count of 2 is ambiguous. A count of 1 is common to both kinds of world: there the network cannot yet know
which kind it is in. This sets a floor on what any arm can recover: the count-1 positions (about a quarter) are
unrecoverable by any reading of the count.

The record already holds this information in the network's arms without R. Its surprise column is exactly 1 at
every such state, and is below 0.78 at every other revealed state (check6.py). So R makes the count explicit; it
does not add information. The question is whether making it explicit, or experiencing what it means, or both, is
what the network needs.

## 3. Prior art (context, not claims about this testbed)

- **Reject option and selective prediction:** Chow (1970), *On optimum recognition error and reject tradeoff*;
  Geifman and El-Yaniv (2017), *Selective classification for deep neural networks*.
- **Learning to defer:** Madras, Pitassi and Zemel (2018); Mozannar and Sontag (2020).
- **Model criticism:** Box (1980), *Sampling and Bayes' inference in scientific modelling and robustness*;
  posterior predictive checks (Gelman, Meng and Stern 1996).
- **Change and drift detection:** Page (1954), CUSUM; Gama et al. (2014), survey of concept-drift adaptation.
- **Out-of-distribution detection baseline:** Hendrycks and Gimpel (2017).

What this testbed adds is narrow. The signal is not the network's own confidence but the track record of an external
tool that edits itself. The question is whether experience of one world where the tool's edits cannot fit transfers
to other such worlds.

## 4. Worlds, tool, record

All worlds are mod 7, with a in 1..6 and c in 1..6. The tokens are ARC-01's (u_t, o_{t−1}).

| kind | rule | role |
|---|---|---|
| STATIC | x_t = x_0 | training and every set |
| HAW | a x + u | training and every set |
| SHIFT | a x + u + c | training (ID set) |
| NEG | a x − u | NOVEL only |
| DBL | a x + 2u | NOVEL only |
| TRI | a x + 3u | training for the O arms; TRI set (descriptive) |
| NEGOFF | a x − u + c | OUT only |
| QUAD | a x + 4u | OUT only |

- **Tool:** ARC-05's repairing tool (`tasks5.tool5`, unchanged file), with grammar HAW, OFFSET, NEG, DBL. None of
  TRI, NEGOFF or QUAD lies in the grammar.
- **Record:** ARC-05's record (surprise, revealed). The R arms add a third column, min(count / 4, 1)
  (`tasks6.record6`).

## 5. Arms

All new arms use ARC-05's TX configuration: ARC-04b's TS model (`model4b`, unchanged), with W_ctx widened to the
record's width (`model6`, zeros at the start). Training matches train5.py: 4000 steps, D 64, L 4, batch 32, length
24, p_obs 0.35, Adam lr 1e-3 with a 200-step warm-up and cosine decay to 0.1, stream seed 40000 + seed. Seeds are
0, 1 and 2.

| arm | count visible (R) | outside world in training (O) | source |
|---|---|---|---|
| TS | no repair at all (ARC-04's tool) | no | ARC-04b models, reused (MODELS.sha256) |
| TX | no | no | ARC-05 models, reused (MODELS.sha256) |
| TXR | yes | no | new |
| TXO | no | yes: STATIC/HAW/SHIFT/TRI at 0.3/0.3/0.3/0.1 | new |
| TXRO | yes | yes | new |

Pairings:

- TXR draws exactly TX's training stream: the same batches, and an identical start, because W_ctx's new row starts
  at zero.
- TXO and TXRO share one stream.
- train6.py's TX arm reproduces ARC-05's train5.py exactly. check6.py found a maximum parameter difference of 0 after
  30 steps.

Comparator **TX+rule3** is a one-line hand rule with no learning. It takes TX's predictive and replaces it with the
uniform distribution at every position where the count is at least 3. TX+rule2 (threshold 2) is descriptive.

## 6. Expectations (registered; p = this lab's prior that each holds)

Metrics are means over the three seeds.

- **OUT_after** is the after-contradiction excess (from t = 3), averaged over NEGOFF and QUAD.
- **OUT_after_c3p** is the same quantity restricted to positions where the count is at least 3.
- **NOVEL_after** is the after-contradiction excess averaged over NEG and DBL.
- **combined** is the mean of the mixture excess on ID, NOVEL and OUT.

| id | expectation | p |
|---|---|---|
| D1 | **The levers together work on unseen outside worlds:** TXRO OUT_after ≤ 0.75 × TX OUT_after. | 0.55 |
| D2 | **No harm where the evidence is decisive:** TXRO OUT_after_c3p ≤ TS OUT_after_c3p + 0.3. | 0.5 |
| D3 | **Visibility alone is not enough:** TXR OUT_after ≥ 0.9 × TX OUT_after. Without an outside world in training, a high count never meant "distrust". | 0.6 |
| D4 | **Experience alone recovers most of it:** the gain TX − TXRO on OUT_after exceeds 0.1, and the gain TX − TXO is at least half of it. The surprise column already marks every failed repair. | 0.55 |
| D5 | **No cost inside the grammar:** TXRO ID mixture excess ≤ TX's + 0.02, and TXRO NOVEL_after ≤ TX's + 0.10. | 0.7 |
| D6 | **Learning beats the one-line rule:** TXRO combined < TX+rule3 combined. | 0.5 |

How the outcomes will be read:

- **D1, D3 and D4 hold:** experience is what teaches a repairing system its limits, and the explicit counter is a
  convenience.
- **D1 holds and D4 fails:** the counter is needed as well as the experience.
- **D1 fails:** at this scale, neither lever teaches the limit.
- **D6 fails:** a fixed rule matches or beats the learned system at this scale. Any claim for learned self-knowledge
  would then need a case the rule cannot handle.

Every outcome is reported, including failures.

## 7. Evaluation

eval6.py uses four sets of 2000 × 24 sequences each, with p_obs 0.35. Each set is scored against the exact oracle for
its own mixture.

| set | kinds | seed |
|---|---|---|
| ID | ARC-04/05's ID set | 921 |
| NOVEL | ARC-05's NOVEL set | 951 |
| OUT | STATIC, HAW, NEGOFF, QUAD | 971 (new) |
| TRI | STATIC, HAW, TRI | 981 (new; descriptive, since TRI is in training for the O arms) |

The same reporting covers every model, every set, and TX+rule3 / TX+rule2: excess and accuracy by kind; before and
after the first contradiction; and the after positions split by count (1, 2, 3 or more). score6.py reports D1–D6
from the 3-seed means, with verdicts per seed as a descriptive check.

## 8. Run plan

1. check6.py, output in results/check6.json:
   - the count read off the record equals the count from the tool's predictive;
   - record width 2 equals record5;
   - train6 TX reproduces train5 exactly;
   - a width-3 model with a zero third row equals the width-2 model.
   All four checks passed before this file was hashed.
2. Training runs in three waves, one per seed. Each wave trains TXR, TXO and TXRO in parallel, three processes on four
   CPUs.
3. A single evaluation process covers all 15 models. ARC-04b's OOM came from three parallel evaluations.
4. Scoring.

The whole run is CPU-only, with no external calls, no spending and no protected material.

## 9. Disclosures

- TX's and TS's outside-grammar results on TRI and NEGOFF (ARC-05 post hoc, seed 961) were known when the thresholds
  were set. The OUT set uses a new seed and one new kind (QUAD). TRI is now a training world, so its set is
  descriptive only.
- The count shares in §2 come from model-free draws (seed 5).
- A 30-step smoke run sent untrained models through train6, eval6 and score6 to check the code paths. Only the
  structure of its output and the OUT count shares (a property of the sequences) were looked at.

## 10. Deviation policy

- If a process is killed or crashes, the same frozen script is re-run and the deviation is disclosed.
- Thresholds, sets and metrics do not change after this commit.
- Post-hoc analyses are labelled post hoc, and their scripts are committed with written expectations before they run.

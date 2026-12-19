# ARC-09: one set of weights, four architectures, chosen by evidence

Preregistration. Written, hashed and committed before any supernet is trained beyond a smoke run (3–8 steps).
Append-only after commit.

## 1. Question

The owner asked two questions:

- Could an AI dynamically modify its own cognitive architecture depending on the problem it is solving?
- Could different architectural configurations of the same model produce complementary forms of intelligence?

This lab's earlier answers were mostly negative about *learned* switches.

- **ARC-03:** a learned gate over recurrence picked an architecture per problem, but the wrong way round. With a
  price on the gate, it shut before the loop became useful: a configuration was judged before it could earn its keep.
- **ARC-04:** the gate learned what it could see in the tokens, not whether the tool was wrong. A router told each
  sequence's true kind would have gained 6% (post hoc).
- **ARC-06:** the network learned the limits of its tool only by experiencing a world outside them.

ARC-09 tests a different design. Self-reconfiguration is done by inference, not by a learned policy.

1. **A supernet.** One network can run as four architectures:
   - plain;
   - with ARC-01's cross-time recirculation loop;
   - with ARC-05's repairing tool and its record;
   - with both.

   It is trained with one configuration drawn at random at each step, so every configuration is trained and none is
   starved (the once-for-all / weight-sharing approach).
2. **Bayesian averaging over its own configurations, per problem.** At test time, each configuration's weight on a
   sequence is proportional to its probability of every state that sequence has revealed so far. Nothing is learned
   for the choice.

   For each sequence, the mixture's summed log-loss on the revealed states is at most the best configuration's plus
   ln 4. This is a bound a learned router does not have (Vovk 1990; Cesa-Bianchi & Lugosi 2006, ch. 3).
3. **Lazy.** The supernet runs as its tool configuration until the tool is first contradicted. Only then are the
   other configurations run, over the whole history, and averaged. This is ARC-08's principle applied to
   architecture: widen the repertoire only when refuted.

The questions are these:

- Does a model that reconfigures itself this way handle worlds outside its training without ever having seen one?
  (ARC-06 needed the experience.)
- Does one set of weights do what a team of separately trained models does?
- Is diversity of architecture a better source of complementary errors than diversity of training seed? This is a
  toy-scale case of the lab's thesis that combining models with shared weaknesses hits a ceiling.
- What does hosting four architectures cost in distribution?

## 2. What is already known (disclosed)

### 2.1 Development statistics with existing models only

These are the scratch script stats9dev.py and fs9dev.py, not committed. They used fresh development sets: seeds
11–15, 1000 × 24 sequences per set, the same five kinds of set as §5. No supernet was trained for them.

Models:

- **TX:** ARC-05, the repairing tool.
- **P64:** ARC-04's plain model.
- **R:** ARC-04's loop model.
- **TXO:** ARC-06, trained with an outside world.

Teams, both run under the LAZY rule:

- **TEAM** = {P64, TX}, with TX as the default.
- **SEED** = {TX of seed k, TX of seed k+1}.

Excess NLL over the exact oracle, mean of three seeds. "after" is from t = 3, after the HAW family's first
contradiction.

| system | ID | NOVEL | NOVEL_after | OUT | OUT_after | TRI_after | FAR | FAR_after | combined4 |
|---|---|---|---|---|---|---|---|---|---|
| TX | 0.073 | 0.130 | 0.120 | 1.271 | 3.668 | 3.767 | 1.302 | 3.706 | 0.694 |
| P64 | 0.862 | 1.035 | 1.902 | 0.988 | 1.850 | 1.928 | 0.961 | 1.811 | 0.961 |
| R | 0.860 | 1.035 | 1.904 | 0.989 | 1.853 | 1.934 | 0.959 | 1.809 | 0.961 |
| TXO | 0.083 | 0.145 | 0.172 | 0.737 | 2.054 | 2.007 | 0.769 | 2.087 | 0.433 |
| TEAM (lazy) | 0.116 | 0.195 | 0.312 | 0.695 | 1.913 | 1.985 | 0.700 | 1.872 | 0.426 |
| TEAM (eager) | 0.126 | 0.192 | 0.312 | 0.692 | 1.913 | 1.985 | 0.690 | 1.872 | 0.425 |
| TEAM + R (lazy) | 0.135 | 0.224 | 0.399 | 0.685 | 1.885 | 1.959 | 0.690 | 1.841 | 0.433 |
| SEED (lazy) | 0.073 | 0.130 | 0.119 | 1.238 | 3.565 | 3.662 | 1.267 | 3.601 | 0.677 |
| SEED (eager) | 0.072 | 0.129 | 0.119 | 1.236 | 3.565 | 3.662 | 1.266 | 3.601 | 0.676 |
| {P64, TXO} (lazy) | 0.122 | 0.206 | 0.353 | 0.680 | 1.881 | 1.917 | 0.691 | 1.849 | 0.425 |
| TEAM, trigger at 2nd contradiction | 0.099 | 0.141 | 0.153 | 0.768 | 2.135 | 2.180 | 0.782 | 2.120 | 0.448 |

What this already shows, with separately trained models:

- **Two architectures weighted by evidence match a model trained with an outside world, without any outside world.**
  TEAM's combined4 is 0.426 against TXO's 0.433. TEAM is better outside (OUT_after 1.913 against 2.054; FAR_after
  1.872 against 2.087) and worse in the grammar (NOVEL_after 0.312 against 0.172).
- **Two seeds of one architecture fail together.** SEED gains 0.017 on TX; TEAM gains 0.268.
- **The loop adds nothing here.** R and P64 are indistinguishable, and adding R to the team costs 0.007.
- **The in-grammar cost comes from the trigger.** When the tool is first contradicted on a world its repair will
  fix (NEG, DBL, SHIFT), the plain model gains weight. The tool's corrected predictions then need several revealed
  states to win it back.

Two weighting rules were tried on the development sets and rejected:

- **Fixed-share switching** (Herbster & Warmuth 1998), at rates 0.01, 0.03, 0.1 and 0.2, was worse at every rate,
  on every set (combined4 0.428 to 0.450).
- **Triggering at the second contradiction** trades in-grammar accuracy for outside accuracy and is worse overall
  (0.448).

The registered rule is plain Bayes, with no switching, triggered at the first contradiction. TEAM's and SEED's results
on the test sets also became known before this file was hashed (§2.2), so R1 and R2 are recorded, not tested. The
supernet's results are unknown.

### 2.2 Other disclosures

- **check9.py** (results/check9.json) uses no supernet. It shows:
  - each configuration of model9 reproduces the corresponding earlier model's logits from that model's weights
    (P, R, TX, RT; max difference 4.4e-8);
  - bma()'s evidence is exactly what the tokens reveal;
  - the ln C bound holds on every sequence.

  It also gives the trigger shares on the five test sets, which are model-free:

  | set | sequences triggered | positions triggered |
  |---|---|---|
  | ID | 34.6% | 23.4% |
  | NOVEL | 49.5% | 33.0% |
  | OUT | 50.1% | 33.4% |
  | TRI | 33.2% | 22.6% |
  | FAR | 50.7% | 33.7% |

  Triggering happens on essentially every sequence of a kind other than STATIC and HAW, and on none of those two.
- **Smoke runs.**
  - An 8-step supernet went through train9 and parts of eval9 on development sets.
  - Then six 3-step supernets (S and SO, seeds 0–2) went through train9, eval9 and score9 on the test sets, as an
    end-to-end check. The 3-step supernets' numbers mean nothing.
  - That smoke run also evaluated the reused models on the test sets, so these test-set values were seen before this
    file was hashed. They are the reference values of H1–H4. Excess NLL, mean of seeds 0–2:

    | system | ID | NOVEL | OUT | FAR | NOVEL_after | OUT_after | TRI_after | FAR_after | combined4 |
    |---|---|---|---|---|---|---|---|---|---|
    | TX | 0.081 | 0.128 | 1.292 | 1.343 | 0.108 | 3.689 | 3.687 | 3.718 | 0.711 |
    | TXO | 0.092 | 0.143 | 0.740 | 0.784 | 0.163 | 2.040 | 1.985 | 2.067 | 0.440 |
    | P64 | 0.846 | 1.009 | 0.972 | 0.963 | 1.904 | 1.830 | 1.926 | 1.799 | 0.948 |
    | TEAM | 0.123 | 0.197 | 0.695 | 0.716 | 0.315 | 1.898 | 1.989 | 1.851 | 0.433 |
    | TEAMEAGER | 0.133 | 0.193 | 0.691 | 0.703 | 0.315 | 1.898 | 1.989 | 1.851 | 0.430 |
    | SEED | 0.080 | 0.128 | 1.258 | 1.308 | 0.107 | 3.587 | 3.587 | 3.614 | 0.694 |
    | SEEDEAGER | 0.079 | 0.127 | 1.256 | 1.307 | 0.107 | 3.587 | 3.587 | 3.614 | 0.692 |

    R1 and R2 are therefore recorded, not tested. The supernets' numbers are not known for any trained supernet.
  - The run also made TX's and TXO's values on ARC-08's sets known before ARC-08 runs; ARC-08's results disclose
    this.
- **Shared CPU.** The development and smoke jobs ran at nice 19 on the fourth CPU while ARC-07's first wave trained
  on the other three. ARC-07's results disclose this.
- **P64's test-set numbers** come from ARC-07's evaluation, which had not finished when this file was written.

## 3. Prior art (citations may acquit; only computed witnesses convict)

- **Weight-sharing supernets and dynamic depth.**
  - One-shot architecture search (Bender et al. 2018).
  - Slimmable networks (Yu et al. 2019).
  - Once-for-all networks (Cai et al. 2020).
  - LayerDrop (Fan et al. 2020).
  - LayerSkip (Elhoushi et al. 2024).
  - Adaptive computation time (Graves 2016).
  - Universal Transformers (Dehghani et al. 2019).
  - Mixture-of-Depths (Raposo et al. 2024).
  - The survey of dynamic networks by Han et al. (2021).

  These train one network to run as many sub-architectures, then pick one per deployment, or per token by a learned
  router.
- **Prediction with expert advice and model averaging.**
  - Vovk's aggregating algorithm (1990).
  - Weighted majority (Littlestone & Warmuth 1994).
  - Fixed share (Herbster & Warmuth 1998).
  - Cesa-Bianchi & Lugosi (2006).
  - Bayesian model averaging (Hoeting et al. 1999).
  - Prequential analysis (Dawid 1984).
- **Ensembles and diversity.**
  - Deep ensembles (Lakshminarayanan et al. 2017).
  - Loss-landscape view of seed ensembles (Fort et al. 2019).
  - Hyperparameter ensembles (Wenzel et al. 2020).
  - Neural ensemble search, which finds that diversity of architecture adds beyond seeds (Zaidi et al. 2021).
  - Diversity measures (Kuncheva & Whitaker 2003).
- **Learned routing collapse.** Shazeer et al. 2017, and this lab's ARC-03.

What ARC-09 adds is the combination, tested against exact oracles:

- the configurations of one weight-shared network are weighted per sequence by prequential evidence;
- extra configurations are run only after the default is refuted;
- the result is compared with a learned-limits model, seed and architecture teams, and the per-sequence oracle.

This lab has not searched exhaustively for the combination. It may exist.

## 4. Systems

| system | what it is |
|---|---|
| S | supernet: ARC-05's stream exactly (STATIC/HAW/SHIFT; the batches TX saw), one configuration drawn per step |
| SO | supernet: ARC-06's TXO stream (STATIC/HAW/SHIFT/TRI at 0.3/0.3/0.3/0.1) |
| S/plain, /loop, /tool, /both | one fixed configuration of S |
| S/EAGER4 | Bayesian averaging over the four configurations at every position |
| **S/LAZY4** | **the primary system:** S/tool until the tool's first contradiction, then S/EAGER4 (weights over the whole history) |
| S/LAZY2, S/EAGER2 | the same over {plain, tool} |
| S/ORACLE4 | per sequence, the configuration with the lowest summed excess, chosen by the truth (a reference, not a system) |
| TX, TXO, P64 | ARC-05, ARC-06 and ARC-04 models, reused, seeds 0–2 |
| TEAM | LAZY over separately trained {P64_k, TX_k}; TEAMEAGER is the eager version |
| SEED | LAZY over {TX_k, TX_(k+1 mod 3)}; SEEDEAGER is the eager version |

The supernet (model9.py) is ARC-04's RT network (loop and tool routes) with ARC-04b's record route. The record's
input is widened by a one-hot of the configuration, so the shared weights know which architecture they run. A route
that is off is absent.

It has 202,752 parameters; TX has 202,368 and P64 201,792. Training follows ARC-05/06:

- D 64, L 4, 4000 steps, batch 32, length 24, p_obs 0.35;
- Adam lr 1e-3, 200 warm-up steps, cosine decay to 0.1;
- the data stream is seeded 40000 + seed;
- configuration draws come from a separate generator seeded 50000 + seed, about 1000 steps per configuration.

## 5. Evaluation

eval9.py uses ARC-08's five sets, rebuilt with the same seeds:

| set | seed |
|---|---|
| ID | 921 |
| NOVEL | 951 |
| OUT | 971 |
| TRI | 981 |
| FAR | 993 |

Each set is 2000 × 24 and is scored against its exact oracle. Every tool model reads the repairing tool's record of
width 2.

Metrics, as in score9.py:

- mixture excess per set;
- NOVEL_after (NEG and DBL), OUT_after (NEGOFF and QUAD), TRI_after and FAR_after (SQR and FIB), each from t = 3
  after the HAW family's first contradiction;
- combined4: the mean excess over ID, NOVEL, OUT and FAR (ARC-08's definition).

All are means over seeds 0–2. Diagnostics:

- LAZY4's posterior weights by set and kind at triggered positions;
- ORACLE4's choice shares;
- the wall time of each configuration's forward pass and of the tool's record.

## 6. Expectations (registered; p = this lab's prior)

| id | expectation | p |
|---|---|---|
| H1 | **Self-reconfiguration pays:** S/LAZY4 combined4 ≤ TX combined4 − 0.15, and S/LAZY4 OUT_after ≤ TX OUT_after − 1.0. | 0.8 |
| H2 | **No outside experience needed:** S/LAZY4 OUT_after ≤ TXO OUT_after, and S/LAZY4 FAR_after ≤ TXO FAR_after. TXO trained on an outside world; S never saw one. | 0.6 |
| H3 | **One set of weights does a team's work:** S/LAZY4 combined4 ≤ TEAM combined4 + 0.05. TEAM has two separately trained models and twice the parameters. | 0.55 |
| H4 | **Architecture, not seed, gives complementary errors:** S/LAZY2 combined4 ≤ SEED combined4 − 0.15. Both average two predictors. | 0.75 |
| H5 | **Hosting costs little in distribution:** S/tool ID ≤ TX ID + 0.03, and S/plain ID ≤ P64 ID + 0.05. | 0.45 |
| H6 | **Recurrence is not a complementary form here:** S/LAZY2 combined4 ≤ S/LAZY4 combined4 + 0.01. | 0.75 |
| H7 | **Experience adds to self-reconfiguration:** SO/LAZY4 combined4 < S/LAZY4 combined4 − 0.01. | 0.3 |
| R1 | Replication of §2.1: TEAM combined4 ≤ TXO combined4 + 0.02. Recorded, not tested: known from the smoke run (§2.2). | known |
| R2 | Replication of §2.1: SEED combined4 ≥ TX combined4 − 0.05 (seed teams gain little). Recorded, not tested: known from the smoke run (§2.2). | known |

Verdicts per seed are reported as a descriptive check.

How the outcomes will be read:

- **H1 and H2 hold:** a model that weighs its own architectures by evidence handles worlds outside its training
  about as well as one that was trained on such a world. Architectural self-selection can stand in for the
  experience of failure.
- **H3 holds:** one set of weights does what a team of two separately trained models does, at half the parameters.
- **H4 and R2 hold:** complementary errors come from architecture, not from training seed. Seed ensembles share
  their blind spots.
- **H5 fails:** four architectures in one set of weights cost in-distribution accuracy. The size of the cost is the
  result.
- **H6 holds:** in this testbed recurrence is never a complementary form. It is selected nowhere it matters.
- **H7 fails:** once a model can reconfigure itself by evidence, experience of an outside world adds nothing.

Every system here averages *given* predictors. None invents a new one: that is ARC-08's question, not this one.

## 7. Costs

S/EAGER4 runs four forward passes; the loop configurations are serial over t and slower. S/LAZY4 runs the tool
configuration always, and the other three only on triggered sequences. Those shares are in §2.2 and known in
advance, so cost is recorded, not tested. eval9.py records wall times per configuration and set.

## 8. Run plan

Everything is CPU only: no external calls, no spending and no protected material. The run starts after ARC-07's run
and ARC-08's run have finished, so as not to disturb ARC-07's wall-time measurements.

1. Train S seeds 0–2 in parallel.
2. Train SO seeds 0–2 in parallel.
3. Run one evaluation process over S, SO, TX, TXO and P64 (15 models).
4. Score.

The estimated time is about 30 minutes of training and 15 minutes of evaluation.

## 9. Deviation policy

- If a process is killed or crashes, the same frozen script is re-run and the deviation is disclosed.
- Thresholds, sets and metrics do not change after this commit.
- Post-hoc analyses are labelled post hoc, and their scripts are committed with written expectations before they
  run.

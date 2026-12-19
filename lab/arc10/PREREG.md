# ARC-10: restart the record when the architecture changes

Preregistration. Written, hashed and committed before any ARC-10 system was run on the TEST sets. No model is trained:
every model is reused from ARC-04 to ARC-08.

## 1. Question

ARC-08's growing tool was near-oracle once it had grown, but the networks around it trusted it badly: one trusted it
before growth, when it was wrong, and the other distrusted it after growth, when it was right. ARC-09 weighed
configurations by their record and did well, but paid inside the grammar. There the repairing tool had been wrong
once, before it repaired itself, and its record kept that against it.

Both failures have one cause. A component that changes its own architecture is judged on a record that its earlier
self earned. ARC-10 tests the remedy: **when a component's architecture changes, the comparison starts again.**

The system (GP_RESET) has two members:

- G, ARC-08's LX0 (the growing tool's network);
- P, ARC-04's plain transformer.

It averages G and P by Bayesian evidence (equal prior), and restarts the comparison at the position where the tool
grows. The question has two sides:

1. Does the restart cure the over-long memory, so that growth's near-oracle accuracy is used as soon as it exists?
2. Does it stay safe? Restarting on *every* self-change (each repair of ARC-05's tool) should forgive a tool that is
   wrong again and again outside its grammar. The principle should hold only for rare, structural changes.

This is the owner's first question again, from the inside: a system that changes its own architecture also has to
change how it judges itself.

## 2. What is already known (development, disclosed)

All development used two fresh development groups of sets, built like ARC-08's from seeds 1121/1151/1171/1181/1193
(D1) and 1221/1251/1271/1281/1293 (D2). Neither will be used again. The members were the models registered here.

Combined score (mean excess over ID, NOVEL, OUT and FAR), mean of three seeds:

| system | D1 | D2 |
|---|---|---|
| LX0 (G alone) | 0.522 | 0.536 |
| LXS (ARC-08's best arm) | 0.385 | 0.389 |
| P64 (P alone) | 0.950 | 0.965 |
| TX | 0.712 | 0.721 |
| GP_FULL (no restart) | 0.366 | 0.370 |
| **GP_RESET** | **0.307** | **0.314** |
| GP_SPEC (specialists) | 0.309 | 0.316 |
| GP_RESETL (lazy) | 0.323 | 0.329 |
| TP_FULL (ARC-09's team, eager) | 0.431 | 0.440 |
| TP_RESETR (restart at every repair) | 0.460 | 0.468 |

Further D1 figures (D2 within 0.03 on each):

| system | ID | NOVEL_after | OUT_after | OUT_after_grown | FIB_after |
|---|---|---|---|---|---|
| LX0 | 0.047 | 0.067 | 1.128 | 0.105 | 3.959 |
| P64 | 0.849 | 1.906 | 1.838 | 1.936 | 1.781 |
| GP_FULL | 0.100 | 0.149 | 1.298 | 1.178 | 1.874 |
| GP_RESET | 0.100 | 0.149 | 0.534 | 0.242 | 1.960 |
| TP_FULL | 0.127 | 0.310 | 1.899 | 1.975 | 1.842 |
| TP_RESETR | 0.106 | 0.225 | 2.135 | 2.237 | 2.093 |

Hindsight choice of one member per sequence (GP_HIND) reached 0.292 on D1.

Choices made on development data, before this file:

- **Eager weighting** from position 0, not lazy weighting after the first contradiction as in ARC-09. On D1, eager
  scored 0.307 and lazy 0.323. GP_RESETL is kept as a descriptive row.
- **An equal prior.** Priors of 0.8 and 0.95 on G gave 0.311 and 0.353 on D1, no better.
- **RESET is the primary system, SPEC the alternative.** They tied on development data.

The development code was scratch. eval10.py and weigh10.py reproduce its D1 numbers to within 1e−9.

The members' numbers on ARC-08's sets (the REF group below) are known from ARC-07, ARC-08 and ARC-09. Their numbers on
the TEST sets are not: those sets are generated for the first time by the run.

## 3. Members and sets

| member | model | parameters |
|---|---|---|
| LX0, LXS | ARC-08's models with the LAZY (growing) tool | 202,368 each |
| P64 | ARC-04's plain transformer | 201,792 |
| TX | ARC-05's model with the repairing tool | 202,368 |
| TXO | ARC-06's TX, trained with one outside world | 202,368 |
| P256 | ARC-07's plain transformer at 16× P64's parameters | 3,166,464 |

Each member has seeds 0–2, hashed in MODELS.sha256.

Sets are 2000 × 24 each, p_obs 0.35, each scored against the exact oracle of its own mixture, with ARC-08's kinds:
ID, NOVEL, OUT, TRI, FAR.

- **TEST:** fresh seeds 3021, 3051, 3071, 3081, 3093. All verdicts use TEST.
- **REF:** ARC-08's sets (seeds 921, 951, 971, 981, 993). Descriptive, for comparison with ARC-08 and ARC-09.

## 4. Systems (weigh10.py; per seed k, G = LX0_k, P = P64_k, T = TX_k)

| system | rule |
|---|---|
| GP_FULL | Bayesian model averaging over {G, P}: equal prior, weights from the states revealed so far |
| **GP_RESET** | the same, with the comparison restarted where the LAZY tool grows (**primary**) |
| GP_SPEC | specialists: G before and after growth are two experts, each asleep while the other is awake |
| GP_RESETL | GP_RESET after the repairing tool's first contradiction; G alone before it (descriptive) |
| GSP_RESET | GP_RESET with LXS in G's place (descriptive) |
| TP_FULL | Bayesian model averaging over {T, P} (ARC-09's TEAMEAGER) |
| TP_RESETR | TP_FULL with the comparison restarted at every repair of the repairing tool |
| GP_HIND | per sequence, the better member in hindsight (reference, not a system) |

Every weight at position t uses only the states revealed by the tokens up to t. Growth and repair are known from the
token at t.

check10.py checks the rules on synthetic predictors (results/check10.json, all pass):

- the rules agree where they should;
- the weights are causal;
- every rule meets its exact loss bound: ln 2 for full averaging and on each restarted segment, ln 3 for the
  specialists.

## 5. Metrics

Excess NLL over the oracle, means of three seeds. Definitions follow ARC-08:

- **NOVEL_after:** NEG and DBL from t = 3, after the HAW family's first contradiction.
- **OUT_after:** NEGOFF and QUAD, on the same positions.
- **OUT_after_grown:** the OUT_after positions where the LAZY tool has grown.
- **FIB_after:** FIB in FAR, on the same positions.
- **combined:** the mean of ID, NOVEL, OUT and FAR.

## 6. Expectations (registered; TEST group; p = this lab's prior)

| id | expectation | p |
|---|---|---|
| H1 | **The restart cures the over-long memory:** GP_RESET OUT_after_grown ≤ 0.4 × GP_FULL OUT_after_grown. | 0.9 |
| H2 | **A new best:** GP_RESET combined ≤ min(LXS, GP_FULL, TP_FULL) combined − 0.03. | 0.85 |
| H3 | **ARC-08's failed H1 is met without training:** GP_RESET OUT_after ≤ 0.5 × TXO OUT_after. | 0.85 |
| H4 | **Limits beyond the grown space without experience:** GP_RESET FIB_after ≤ P64 FIB_after + 0.3, and ≤ LX0 FIB_after − 1.5. | 0.75 |
| H5 | **A smaller in-grammar cost than ARC-09's team:** GP_RESET ID ≤ TP_FULL ID − 0.015, and NOVEL_after ≤ TP_FULL NOVEL_after − 0.1. | 0.75 |
| H6 | **Restarting on every self-change is not safe:** TP_RESETR combined ≥ TP_FULL combined + 0.015, while TP_RESETR ID ≤ TP_FULL ID − 0.01. It helps inside the grammar and costs more outside. | 0.75 |
| H7 | **Specialists and restart agree:** abs(GP_SPEC − GP_RESET) combined ≤ 0.015. | 0.85 |
| H8 | **Smaller beats larger:** GP_RESET combined ≤ 0.5 × P256 combined. Its two members have 404,160 parameters together, an eighth of P256's. | 0.95 |

Verdicts per seed, and on REF, are reported as descriptive checks.

How the outcomes will be read:

- **H1–H3 hold:** the main obstacle to using a self-growing tool was not the tool and not the learned trust. It was
  that the record outlived the architecture that earned it. A rule of one line fixes it without training.
- **H6 holds:** the rule is not "forget on every change". A component that changes often has to be judged across its
  changes, or it is forgiven forever.
- **H4 fails:** the evidence weighting reacts too slowly when the grown tool is wrong. The restart then costs where
  growth fails.
- **H5 fails:** the in-grammar cost comes from the uniform prior, not from the record.

## 7. Prior art (context)

- **The catch-up phenomenon.** van Erven, Grünwald and de Rooij (2007, 2012), "Catching up faster by switching
  sooner". Bayesian model averaging is slow to move to a model that only starts predicting better later. Their
  switch distribution fixes this. ARC-10's restart is a special case of a switch prior that puts all its mass on one
  known switch point: growth.
- **Specialists / sleeping experts:** Blum (1997); Freund, Schapire, Singer and Warmuth (1997).
- **Tracking the best expert:** Herbster and Warmuth (1998), fixed share. ARC-09's development found fixed share
  worse than plain averaging at every rate.
- **Changepoint detection:** Adams and MacKay (2007), Bayesian online changepoint detection. Here the changepoint
  is not inferred: the component announces it.
- **Prequential analysis:** Dawid (1984).

## 8. Run plan and costs

`run10.sh`:

1. Check FREEZE and MODELS.
2. Run check10.
3. Run one evaluation process over both groups.
4. Score.

It is CPU only: no training, no external calls, no spending and no protected material. The estimated time is
25–30 minutes, most of it P256's forward passes.

GP_RESET runs two small networks and the LAZY tool on every sequence. It records each member's forward-pass time.

## 9. Disclosures

- Everything in §2 was seen before this file was written. The thresholds of H1–H8 were set from D1 and D2. Every
  margin is at least the D1–D2 spread.
- The REF group's member values are known from earlier experiments, which is why REF is descriptive only.
- No system's output on the TEST sets exists.
- During development the scratch and committed code ran at nice 19 alongside nothing else of this lab's. No
  hypothesis depends on wall time.

## 10. Deviation policy

- If a process is killed or crashes, the same frozen script is re-run and the deviation is disclosed.
- Thresholds, sets and metrics do not change after this commit.
- Post-hoc analyses are labelled post hoc, and their scripts are committed with written expectations before they
  run.

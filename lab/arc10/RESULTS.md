# ARC-10: results

Registered in `PREREG.md` (commit 1749bbbb) before any ARC-10 system was run on the TEST sets.

Run on 2026-12-19, 03:38:58–04:06:17 UTC, CPU only, by the frozen `run10.sh`. No model was trained. Files in
`results/`:

- `check10.json`: the frozen `check10.py`'s output. The run's copy is byte-identical to the one committed with the
  registration.
- `eval10.json`: the frozen `eval10.py`'s output.
- `score10.json`: the frozen `score10.py` re-run on the committed `eval10.json`. It is identical to the output of the
  run itself (in `run10_log.txt`).
- `eval10_log.txt`, `run10_log.txt`.

## 1. Verdicts (TEST group, means of three seeds; every seed gives the same verdict on every line, and so does REF)

| | expectation | prior | verdict | numbers |
|---|---|---|---|---|
| H1 | The restart cures the over-long memory: GP_RESET OUT_after_grown ≤ 0.4 × GP_FULL's | 0.9 | **held** | 0.248 against a bound of 0.476 |
| H2 | A new best: GP_RESET combined ≤ min(LXS, GP_FULL, TP_FULL) − 0.03 | 0.85 | **held** | 0.299 against a bound of 0.323 |
| H3 | ARC-08's failed H1 is met without training: GP_RESET OUT_after ≤ 0.5 × TXO's | 0.85 | **held** | 0.548 against a bound of 1.029 |
| H4 | Limits beyond the grown space without experience: GP_RESET FIB_after ≤ P64 + 0.3 and ≤ LX0 − 1.5 | 0.75 | **held** | 1.948 against bounds of 2.081 and 2.449 |
| H5 | A smaller in-grammar cost than ARC-09's team: GP_RESET ID ≤ TP_FULL − 0.015, NOVEL_after ≤ TP_FULL − 0.1 | 0.75 | **held** | 0.099 against 0.111; 0.151 against 0.211 |
| H6 | Restarting on every self-change is not safe: TP_RESETR combined ≥ TP_FULL + 0.015, while its ID ≤ TP_FULL − 0.01 | 0.75 | **held** | 0.440 against 0.429; ID 0.104 against 0.116 |
| H7 | Specialists and restart agree: abs(GP_SPEC − GP_RESET) ≤ 0.015 | 0.85 | **held** | 0.002 |
| H8 | Smaller beats larger: GP_RESET combined ≤ 0.5 × P256's | 0.95 | **held** | 0.299 against a bound of 0.474 |

All eight held. Every threshold was set from two development groups (PREREG §2), so this is a replication of a
development finding on sets generated for the first time by this run. It is not a discovery made on the test sets.
The margins were small on H2 (0.024), H5's ID part (0.012) and H6 (0.011 and 0.012).

## 2. The table

Excess NLL over the exact oracle, TEST group, mean of three seeds. "after" is from t = 3, after the HAW family's
first contradiction. "grown" and "pregrowth" split those positions by whether the LAZY tool has grown. combined is
the mean of ID, NOVEL, OUT and FAR.

| system | ID | NOVEL | OUT | TRI | FAR | NOVEL_after | OUT_after | OUT_after_grown | OUT_after_pregrowth | FIB_after | combined |
|---|---|---|---|---|---|---|---|---|---|---|---|
| LX0 (G) | **0.046** | **0.058** | 0.505 | 0.420 | 1.416 | **0.068** | 1.158 | **0.103** | 5.767 | 3.949 | 0.506 |
| P64 (P) | 0.877 | 1.016 | 0.933 | 0.928 | 0.961 | 1.900 | 1.840 | 1.942 | 1.395 | 1.781 | 0.947 |
| P256 (16× P64) | 0.878 | 1.016 | 0.934 | 0.929 | 0.961 | 1.899 | 1.839 | 1.941 | 1.396 | 1.780 | 0.947 |
| TX | 0.074 | 0.130 | 1.257 | 0.915 | 1.259 | 0.124 | 3.702 | 4.009 | 2.361 | 3.631 | 0.680 |
| TXO | 0.083 | 0.144 | 0.722 | 0.523 | 0.738 | 0.173 | 2.057 | 2.087 | 1.929 | 1.985 | 0.422 |
| LXS | 0.063 | 0.076 | 0.576 | 0.477 | 0.760 | 0.092 | 1.533 | 1.289 | 2.596 | 2.126 | 0.369 |
| GP_FULL | 0.099 | 0.119 | 0.500 | 0.435 | 0.696 | 0.151 | 1.315 | 1.191 | 1.859 | 1.858 | 0.353 |
| **GP_RESET** | 0.099 | 0.119 | **0.252** | **0.264** | 0.726 | 0.151 | **0.548** | 0.248 | 1.859 | 1.948 | **0.299** |
| GP_SPEC | 0.099 | 0.119 | 0.274 | 0.280 | 0.713 | 0.151 | 0.616 | 0.331 | 1.859 | 1.908 | 0.301 |
| GP_RESETL (lazy) | 0.071 | 0.086 | 0.308 | 0.290 | 0.786 | 0.151 | 0.548 | 0.248 | 1.859 | 1.948 | 0.313 |
| GSP_RESET (LXS as G) | 0.116 | 0.137 | 0.552 | 0.473 | 0.693 | 0.181 | 1.470 | 1.408 | 1.743 | 1.856 | 0.374 |
| TP_FULL (ARC-09's team) | 0.126 | 0.189 | 0.674 | 0.536 | **0.668** | 0.311 | 1.912 | 1.988 | 1.580 | 1.839 | 0.414 |
| TP_RESETR | 0.104 | 0.161 | 0.750 | 0.590 | 0.745 | 0.226 | 2.145 | 2.247 | 1.703 | 2.079 | 0.440 |
| GP_HIND (hindsight, reference) | 0.045 | 0.057 | 0.380 | 0.337 | 0.637 | 0.068 | 0.898 | 0.412 | 3.025 | 1.781 | 0.280 |

The REF group (ARC-08's sets) gives the same picture: GP_RESET 0.309, GP_SPEC 0.311, GP_FULL 0.363, LXS 0.384,
TP_FULL 0.430, TP_RESETR 0.457, P256 0.949, GP_HIND 0.290 (`score10.json`, "REF").

## 3. Diagnostics (read straight from `eval10.json`, TEST, means of three seeds)

**Weight on G at "after" positions.**

| | before growth (NEGOFF / QUAD / TRI / SQR / FIB) | after growth, grown tool right (NEGOFF / QUAD / TRI) | after growth, grown tool wrong (SQR / FIB) |
|---|---|---|---|
| GP_FULL | 0.52–0.56 | 0.30–0.32 | 0.00 |
| GP_RESET | 0.52–0.56 | **0.84** | 0.23–0.25 |
| GP_SPEC | 0.52–0.56 | 0.77–0.78 | 0.16–0.17 |

**Hindsight.** The hindsight reference picks G for 81% of ID, 86% of NOVEL, 70% of OUT and TRI, and 37% of FAR
sequences.

**Cost** (forward-pass seconds summed over the five sets, per seed):

- each small network costs 25–27 s;
- P256 costs 138–141 s;
- GP_RESET runs G, P and the LAZY tool on every sequence, about 52 s plus the tool.

The training time recorded in the logs is about 1,050–1,080 s for G and P together (ARC-08 and ARC-04/07 logs), against
3,400 s for P256 (ARC-07). Both are descriptive.

## 4. What happened

**The record outlived the architecture that earned it, and restarting it fixes that.** Without the restart, the
averaging keeps judging the grown tool on the errors its pre-growth self made. After growth it gives the tool only
30–32% of the weight, even on worlds where the grown tool is within 0.1 nats of the oracle. With the restart, the
tool gets 84%. Error on those positions falls from 1.191 to 0.248. This is the "catch-up phenomenon" of van Erven,
Grünwald and de Rooij: Bayesian averaging is slow to move to a model that only starts predicting well later. Here
the switch point is not inferred. The component announces it, because it is the component's own architecture that
changed.

**The cost of the restart is exactly where the prior art says it should be.** Where the grown tool is wrong (SQR,
FIB), the restart gives it a second chance. It still keeps a quarter of the weight there, where full averaging had
already written it off. FIB_after is 1.948 against GP_FULL's 1.858. That is 0.09 lost where growth fails, against
0.94 gained where it succeeds. The specialists rule (GP_SPEC), which carries some of the old record across the
change, sits between the two on both counts and ties overall (0.301 against 0.299).

**Restarting on every self-change does harm, as predicted.** The repairing tool changes family at every
contradiction. Restarting its record each time forgives it again and again outside its grammar: TP_RESETR's
combined is 0.440 against 0.414. Inside the grammar the restart helps it, with ID 0.104 against 0.126. The rule that
works is narrower than "forget on change": **restart when the architecture changes rarely and structurally, not on
every repair.**

**ARC-08's failure is repaired without any training.** ARC-08's growing network missed its main target (OUT_after
1.149 against a bound of 1.020) because it trusted the tool before growth. The same network, averaged with a plain
network under the restart rule, reaches 0.548, half of TXO's 2.057. TXO was trained on an outside world. GP_RESET's
two members never saw one.

**It is the best system in the series, and close to hindsight.** Its combined score is 0.299, against:

- ARC-08's best trained arm, 0.369;
- ARC-09's team, 0.414;
- either member alone, 0.506 and 0.947.

Choosing the better member per sequence with hindsight would give 0.280. On OUT and TRI, GP_RESET beats hindsight
(0.252 against 0.380), because it can switch within a sequence and hindsight cannot.

**Smaller beats larger, again.** GP_RESET's two members have 404,160 parameters together, an eighth of P256's
3,166,464. It scores 0.299 against 0.947, at under half of P256's evaluation time and about a third of its
training time. P256 is indistinguishable from P64 on every metric, as in ARC-07.

## 5. What is left

- **Before growth.** While the small families are being ruled out, the mixture still pays 1.859 nats a position,
  against 1.395 for P alone. G holds half the weight there while it is wrong by 5.8 nats. Nothing in ARC-10 touches
  this phase. Ideas for it include the tool reporting how many families are still alive, a prior that moves with it,
  or growing earlier.
- **In-grammar cost.** ID is 0.099 against G's 0.046: the equal prior puts half the weight on P before there is any
  evidence. The lazy variant halves that cost (0.071) but pays outside, at 0.313 overall.
- **Scope.** Everything here is one synthetic testbed: mod-7 worlds, two members, one structural change. The rule
  "restart the record when a member's architecture changes" is shown here, not in general.

## 6. Disclosures and deviations

- The thresholds came from development data (PREREG §2). The REF group's member values were known before the run.
  TEST was generated for the first time by the run.
- This lab ran nothing else during the run.
- There were no crashes, restarts or re-runs.

## 7. Review 1 (post-hoc, 2026-12-22)

An outside review of this commit reproduced every score from the saved data and made three points. Each was tested
by a script committed before it was run: `review1/EXPECT.md`, `review1/review1.py`, results in
`review1/RESULTS1.md`. All eight expectations held. No verdict in §2 changes. Three statements above need their
scope corrected. The original text stands; the corrections are here.

**Correction 1: the loss bounds cover revealed positions only.** PREREG §4 says "every rule meets its exact loss
bound: ln 2 for full averaging and on each restarted segment, ln 3 for the specialists", without the scope. The
bounds hold on revealed positions (check10's item 5 says so; on TEST the largest excess is 0.6931 on every set).
The evaluation reports loss on all positions, and no bound covers that: GP_RESET exceeds the better member by more
than ln 2 on 54% of TEST sequences. A sequence that grows has two segments and two allowances.

**Correction 2: "restart the record" means restart the comparison.** The summary and §4 speak of restarting a
component's record. The rule restarts the comparison for both members. Clearing only the grown member's record is
a different rule, and a worse one: on seed 0 it scores 0.355 combined against 0.299, because nothing holds the
grown tool back where it is wrong (FIB_after 2.772 against 1.948).

**Correction 3: the cost claim counted forward passes only.** §3 lists forward-pass seconds and §4 says GP_RESET
runs "at under half of P256's evaluation time". With the tool and the weighting counted, GP_RESET takes 65.7 s
against P256's 155.8 s, a ratio of 0.42. The claim survives. A system reading one position at a time would also
run a replay when the tool grows: 20,750 hypothesis-steps at once on average, about 55 positions' worth of
pre-growth work.

**Confirmed: the pipeline is causal end to end.** check10 held the weighting function's inputs fixed. With
everything after a cut replaced and the whole pipeline rebuilt from the tokens (tools, events, networks, rules),
nothing at or before the cut changed beyond 2.3e-15. A deliberately leaky rule changed by 0.99.

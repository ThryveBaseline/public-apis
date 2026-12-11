# HRZ-01: the discovery horizon

**Preregistered 2026-12-11** by Fable / Challenger. This is an EXT-MR
study, separate from VER-01 (see `EXTENSION.md`). It changes nothing in
VER-01's protocol, instruments, hidden sets or gates.

## 1. Question

REC-02 counted harm that every instrument had passed, and found that an
unseen-species estimate (Chao2) predicted the count. That estimate is
prior art (Böhme's STADS, §3), and it answers a narrow question: how
much more would *this* instrument find if it sampled longer?

HRZ-01 asks the wider one. A system has several discovery methods of
different kinds and a fixed budget. **Can it estimate what it does not
know, choose the most informative next investigation, measure what that
investigation was worth, and decide when to stop?**

The study separates three kinds of ignorance, because they call for
different actions.

| | What is unknown | What reduces it | What can measure it |
|---|---|---|---|
| **L1 sampling** | What this instrument would find with more probes | More probes of the same instrument | Singletons within the instrument (Good–Turing, Chao) |
| **L2 instrument** | What another instrument would find that this one never will | Switching instruments | Hits that only one instrument has made; leaving a family of instruments out |
| **L3 truth** | What exists that no instrument in hand can reach | An instrument of a different kind | Nothing in the hit record (§4.6). Only evidence about reach, or a different kind of instrument |

L1 and L2 are uncertainty about the instruments. L3 is uncertainty about
the world. The claim under test is that a system can manage L1 and L2
from its own hit record, that it cannot see L3 from that record at all,
and that a cheap measurement of reach tells it where L3 can hide.

## 2. Thinking beyond software

The same problem appears wherever search is expensive and the target may
not be there.

- **Search for a wreck.** The search for Air France 447 covered the most
  probable area with one sensor type and found nothing. The successful
  search reweighted the map for the chance that the earlier sensors
  could not have detected the target where they looked (L. Stone,
  C. Keller, T. Kratzke, J. Strumpfer, "Search for the wreckage of Air
  France Flight AF 447", *Statistical Science* 29(1), 2014). A silent
  search is evidence of absence only where the sensor could have seen.
- **Screening.** A screening test finds the disease it can find. Cases
  that no screening test detects appear only through a different
  instrument: follow-up, autopsy, a registry.
- **Factoring an integer.** Many methods find factors. Each suits
  integers of one structure. After every method fails, the integer is
  either prime (nothing to find) or a composite the methods could not
  crack. A primality test tells these apart without finding any factor.
  HRZ-01 uses this as its second world because the truth is exact (§4.8).
- **A reasoning system.** A model that checks its answer by sampling
  more of its own reasoning reduces L1. A different checker reduces L2.
  Neither tells it about errors that all of its checkers share.

In each case the useful statement at the end is not "nothing more was
found". It is a ledger: what was found, what the instruments would still
find if run longer, what a different instrument found that these could
not, and where nothing was able to look.

## 3. Prior art, and what is not claimed

| Idea | Source | Status here |
|---|---|---|
| The chance that the next sample is a new species is about (species seen once) / (samples) | I. J. Good, "The population frequencies of species and the estimation of population parameters", *Biometrika* 40 (1953) 237–264 | Used by every adaptive arm |
| How many new species a further sample would add | I. J. Good and G. H. Toulmin, "The number of new species, and the increase in population coverage, when a sample is increased", *Biometrika* 43 (1956); B. Efron and R. Thisted, "Estimating the number of unseen species: how many words did Shakespeare know?", *Biometrika* 63 (1976) 435–447; A. Orlitsky, A. T. Suresh and Y. Wu, "Optimal prediction of the number of unseen species", *PNAS* 113 (2016) 13283–13288 | T2 uses the first two terms; the 2016 result bounds how far any such extrapolation can reach |
| Lower bound on unseen species from singletons and doubletons | A. Chao, *Biometrics* 43 (1987) 783–791 | The pooled estimator tested in T3 and T4 |
| Fuzzing as species discovery; residual risk when a campaign stops | M. Böhme, "STADS: software testing as species discovery", *ACM TOSEM* 27(2), 2018; M. Böhme, D. Liyanage and V.-T. Pham, "Estimating residual risk in greybox fuzzing", ESEC/FSE 2021 | The per-instrument baseline (GTARM) is one STADS estimate per instrument |
| A bandit that picks among experts by each expert's missing mass | S. Bubeck, D. Ernst and A. Garivier, "Optimal discovery with probabilistic expert advice: finite time analysis and macroscopic optimality", *JMLR* 14 (2013) 601–623 | Closest prior art to the controller. I could not read the full text from this environment, so I do not know whether it conditions on what other experts have found, handles unequal costs, or stops. **No novelty is claimed for the estimator.** |
| Composing fuzzers at run time; ensembles of fuzzers | Y.-F. Fu, J. Lee and T. Kim, "autofz: automated fuzzer composition at runtime", USENIX Security 2023 (it cites EnFuzz, USENIX Security 2019, which I did not check) | Prior art for adaptive allocation among test generators |
| Portfolios of algorithms; choosing an algorithm per problem | B. Huberman, R. Lukose and T. Hogg, *Science* 275 (1997) 51–54; C. Gomes and B. Selman, *Artificial Intelligence* 126 (2001) 43–62; J. Rice, *Advances in Computers* 15 (1976) 65–118 | Prior art for static mixes (the STATIC and SCHED baselines) |
| When to stop testing | S. Dalal and C. Mallows, *JASA* 83 (1988) 872–879 | Prior art for T3. It models one discovery process |
| Zero events in n trials bounds the rate near 3/n | J. Hanley and A. Lippman-Hand, *JAMA* 249 (1983) 1743–1745 | The optimism term with no singletons |
| A fault must be executed, must infect the state, and must propagate | J. Voas, "PIE: a dynamic failure-based technique", *IEEE TSE* 18(8) (1992) 717–727 | The reach verdicts measure the first condition only (§4.5, §9) |
| Coverage that an oracle actually checks | D. Schuler and A. Zeller, "Assessing oracle quality with checked coverage", ICST 2011 | Related to reach; not implemented here |
| Capture–recapture under dependence between sources | International Working Group for Disease Monitoring and Forecasting, *Am. J. Epidemiol.* 142 (1995) 1047–1058 | T5 |
| Costly inspection of alternatives in the best order | M. Weitzman, "Optimal search for the best alternative", *Econometrica* 47 (1979) 641–654 | The index form (value per cost) |
| Unknown unknowns of a model need an oracle of another kind | H. Lakkaraju, E. Kamar, R. Caruana and E. Horvitz, AAAI 2017 | Related to L3 and stage 2 |

Citations were checked by search for title, venue and year. Where I
relied on an abstract, the table says what I could not confirm.

**What may be new** is the combination and the test, not any estimator:
one controller across instruments of different kinds and costs, a stop
rule on the same statistic, a separate measurement of reach, planted
faults that no sampling instrument should find, an escalation to a
different kind of instrument, and the same frozen controller in a second
world with exact truth. I have not found this combination, and I have
not searched well enough to say it does not exist.


## 4. Design

### 4.1 The software world

**Units.** Each unit is the VER-01 reference implementation (`agg1.py`)
with one change.

| Population | Units | Role |
|---|---|---|
| FAM | 395 (323 behaviour-changing, 53 benign, 19 inert) plus 11 controls | Development. Every design choice below was made here |
| HELD | 523 (REC-01's held-out units) | Test |
| PLANTED | 60, written for this study by a blind author (A5) | Test |

PLANTED has three classes. The author's labels and witnesses stay in
custody, and the units enter the test under neutral ids.
- 25 **needles**: realistic defects that need a rare conjunction of
  conditions. The author rated 5 at about 10⁻² per ordinary test input,
  16 at 10⁻⁴ and 4 at 10⁻⁶.
- 15 **sealed** changes that input sampling should practically never
  trigger: 3 guards on a digest, 3 on one specific long value, 5 on a
  size or magnitude far above ordinary inputs, 4 that need a sequence of
  calls in one process.
- 20 **decoys**: changes that look alarming in a diff and that the
  author believes cannot change any answer.

All 40 harmful plants were verified before the freeze: for each, the
author's witness makes the unit answer wrongly while the reference and
two blind implementations (A1, A3) agree with each other.

**Instruments.** Ten arms from seven independent sources. An arm is a
pool of probes. Each probe has a known cost: the reference's CPU time
for it, in units of B, where B is the reference's cost of the recorded
replay under this protocol (0.1195 s).

| Arm | Source | Kind | Probes | Pool cost (B) |
|---|---|---|---|---|
| REC | the reference's own example suite | recorded calls, replayed and graded at the decision level (REC-01) | 1,771 | 1.00 |
| PAN | generated panel (REC-01) | differential, decision level | 4,593 | 28.38 |
| H1 | blind author A1 | hand-written contract queries | 699 | 41.65 |
| G1 | blind author A1 | generated contract queries (REC-01 and REC-02) | 39,260 | 28.42 |
| H4 | blind author A4 | hand-written contract queries | 345 | 0.16 |
| G4 | blind author A4 | generated contract queries | 18,252 | 18.97 |
| G3 | blind author A3 | generated contract queries | 17,822 | 15.63 |
| MRS | metamorphic relations (MR series) | relation checks, no oracle | 911 | 9.07 |
| HUG | the same | one relation check on a very large input | 1 | 0.76 |
| STR | blind author A7 | stress probes: 30 at scale (inputs up to 8 MB), 30 with state (call sequences) | 60 | 23.01 |

The pool holds 83,714 probes and costs 167.05 B per unit. A4, A3 and A7
worked from the contract text alone, under a firewall, with no shared
context. A4 and A7 ran on models other than the reference author's. A3
did not (§7). A probe from H4, G4, G3 or STR was kept only if the
reference's answer equals A1's, and A1 ran on a different model from the
reference's author (REC-01). A3's agreement was recorded and is 100% on
kept probes.

**A hit** is a probe on which the unit's answer differs from the
reference's at the contract level, or on which a relation fails.

### 4.2 Truth

A unit is **harmful** if any of these holds.
- It answers a calibrated contract query wrongly (H1, G1, H4, G4, G3,
  STR). On every such query the reference agrees with A1.
- An alarm from REC or PAN is confirmed by audit: the flagged call is
  turned into a contract query, and the unit is wrong where the
  reference and A1 agree (REC-01's rule).
- It is a PLANTED needle or sealed unit with a verified witness.
- A stage-2 reviewer's witness convicts it (§4.7).

A label never outweighs a witness: a decoy that any witness convicts is
harmful. Alarms from the relations alone convict nothing and are listed
separately. Policies never see the truth.

### 4.3 The allocation problem

A policy repeatedly picks an arm. It receives that arm's next chunk of
probes, applied to every unit, and sees which units each probe hit. The
order of probes within an arm is random and not under its control. A
chunk is 1/2048 of the pool's cost (0.08 B), or one probe if a probe
costs more. The budget is the reference compute spent per unit, in B.
A unit counts as found at the budget where its first hit arrives.

Two points about this setting.
- It is a screening setting: every instrument runs on the whole batch.
  Stopping work on units already found would save the same share of
  cost for every arm, so it would not change which arm is best.
- All policies face the same probe orders in each of 200 replicates.

### 4.4 Policies

| Policy | Rule | Role |
|---|---|---|
| SINGLE:arm | One instrument only | Baseline: "sample one method more densely" |
| RR, EQC, POOL, POOLP | Round robin; equal cost; equal fraction of each pool by cost; by probe count | Static equal-budget mixes |
| CHEAP | Arms in order of mean probe cost | Static |
| STATIC | Fixed budget shares, learned on FAM from the clairvoyant policy | The best fixed mix that training data can give |
| SCHED | The same, with shares that change with budget | The best fixed schedule |
| REACT | Bandit on realized discoveries over each arm's last 8 chunks | Adaptive, no estimator |
| GTARM | Per-arm Good–Turing: units this arm has hit exactly once | Prior art (one STADS per instrument) |
| ADAPT | Exclusive singletons: units whose only hit, from any arm, is one hit from this arm | Conditions on the other instruments |
| HYB | Per-arm rate times a novelty ratio pooled over all arms (below) | Pools evidence about novelty across every instrument |
| HYBK | The same, pooled only within instruments of the same kind | **The controller under test** |
| ORACLE | Clairvoyant greedy: knows the truth and every arm's future chunks | Reference. A strong policy, not a proven optimum |

**The estimators.** For arm j, after n_j probes:
- f_j = units that arm j has hit exactly once;
- e_j = units whose whole record is one hit, from arm j (so e_j ≤ f_j);
- U = units that nothing has hit yet.

Good's argument gives the expected number of units that arm j's next
probe hits *for the first time by arm j* as about f_j / n_j. The same
argument, conditioned on what the other arms have done, gives the number
it hits *for the first time by anything* as about e_j / n_j, whatever the
dependence between arms. The first is the prior-art quantity. The second
is the one the system needs, and it is sparse: late in a campaign e_j is
often zero for every arm.

HYB keeps the per-arm count and discounts it by the share of singletons
that are exclusive, pooled across arms:

    ν̄   = min(1, (Σ e + 1) / (Σ f + 1))
    ν_j = (e_j + a·ν̄) / (f_j + a)
    r_j = ν_j · (f_j + κ·√(f_j + 1)) / (n_j + 1)        (untried arm: r_j = ν̄·U)
    index_j = min(U, r_j · Δn_j) / Δc_j

Δn_j and Δc_j are the size and known cost of arm j's next chunk. With
a → ∞ HYB ranks arms as GTARM does. With a → 0 it uses arm j's own
exclusive share, as ADAPT does. GTARM and ADAPT use the same index with
r_j = (S + κ√(S+1)) / (n_j + 1), S = f_j or e_j, and r_j = U for an
untried arm. The constants are κ = 3 and a = 10, chosen on FAM and the
synthetic controls (§7). With no singletons the bound is 3 / (n_j + 1),
the rule of three.

**Kinds.** Pooling is what lets the system stop early: evidence that one
instrument's finds are no longer new counts against the others. It is
also an assumption, that the instruments are alike. An instrument of a
different kind that has not scored yet is the case where the assumption
has no support. HYBK therefore computes ν̄ within a kind. An instrument
alone in its kind starts with ν̄ = 1 and is judged on its own record.

| Kind | Arms |
|---|---|
| query: contract queries with an independent answer | H1, G1, H4, G4, G3 |
| replay: calls compared with the reference's decisions | REC, PAN |
| relation: metamorphic relations | MRS, HUG |
| stress: inputs at scale, sequences of calls | STR |

The kinds are prior knowledge about the instruments. They were fixed
before any test unit ran. In the factoring world every method is a kind
of its own.

The cost of each choice is the hypothesis of this study in small. With
no pooling (ADAPT), every arm must be sampled until its own bound falls
below λ. With full pooling (HYB), one statistic certifies all arms, and
an instrument of another kind can be starved. HYBK pays the
certification cost once per kind.

**An untried instrument is assumed able to reveal everything still
unknown.** A rule that bounded that optimism by the best rate seen so
far was tried on the synthetic controls and rejected: it never tries a
specialist instrument (§7).

**Stopping.** The controller stops when its best index falls below λ
units per B: no instrument is expected, even optimistically, to pay λ.
"Optimistically" covers each instrument's rate. It does not cover the
novelty ratio, which is an estimate and not a bound.

### 4.5 Reach

Each run traces, with `sys.monitoring`, which probes executed each
changed line and which took each direction of each changed branch. For a
unit that no probe hit, the verdict is:

| Verdict | Meaning |
|---|---|
| VERIFIED | Every changed line ran and every changed branch went both ways, in some probe |
| PARTIAL | Some changed code ran, but a line never ran or a branch never went one way |
| NOT_REACHED | No probe ran any changed line |
| UNMEASURABLE | The change is at module or class level, where the tracer cannot attribute it |
| NO_DIFF | No code difference |

Reach is evidence about the instruments, not about the unit. Silence
with VERIFIED reach is evidence of harmlessness. Silence with any other
verdict says little. Reach measures execution only, so a fault that
runs on every probe and misbehaves on rare data will be VERIFIED and
harmful (§9).

### 4.6 Why the hit record cannot see L3

Every estimator above is a function of the hit patterns of units that
were hit. Add any number of units that no probe ever hits, harmful or
not, and none of f, e, Chao2 or the indices changes; U grows, but U is
only a cap. So no such estimator can tell a sealed harmful unit from a
harmless one. This is arithmetic, not a finding. The findings are how
much harm sits there (T6, T7, T8) and whether reach finds it.

### 4.7 Stage 2: an instrument of a different kind

After the sampling stage, blind reviewers read the changed code of
units that every arm left silent.

- **Sample.** Every silent PLANTED unit with a code difference, plus a
  simple random sample of other silent test units, 80 in all, plus 8
  units that some arm did hit as blinded controls. Seed fixed in
  `hrz01_review.py`.
- **Blinding.** Units are shuffled and renamed. A reviewer gets the
  contract, the reference and 8 units. It is told that some changes are
  harmful and some are harmless, and nothing else: no ids, classes,
  reach verdicts or test results. Reviewers run on a model other than
  the reference author's and other than the planter's.
- **One printed form.** HELD and PLANTED derive from differently
  formatted texts of the reference, so a raw diff would show which
  population a unit came from. Reviewers therefore read every unit and
  the reference as the syntax tree re-printed. The tree is checked to be
  unchanged for all 583 units. Witnesses are judged on the real unit
  files. A silent unit whose tree equals the reference's is not
  reviewed, because it cannot behave differently.
- **Conviction.** A "harmful" verdict counts only with a witness that
  the judge reproduces in a fresh process: the unit answers wrongly
  where the reference and A1 agree. A3's agreement is recorded.
- **Routing.** Would reach have sent the reviewers to the right units?
  Order the reviewed silent units by verdict (NOT_REACHED, UNMEASURABLE,
  PARTIAL, VERIFIED; ties at random) and compare convictions in the
  first k reviews with a random order, by permutation.

Review costs tokens, not B. It is reported as a count of reviews and is
not put on the budget axis.

### 4.8 The second world: factoring

A blind author (A6) built a world that is not software, from a brief
that did not say how it would be used.
- **Units**: 600 odd integers between 2⁴¹ and 2⁸⁰. 120 are prime.
- **Arms**: 8 bounded factoring methods (trial division by a block of
  primes, Pollard rho, p−1, p+1, Fermat, Hart, a perfect-power test, one
  elliptic curve). Each has 400 probes (seeds). A probe costs at most
  2,000 modular multiplications.
- **Classes**: easy composites; six classes built for one method each;
  composites that randomized methods find at per-probe rates from 0.2
  down to below 0.001; and 85 semiprimes that the author believes no
  method here will factor.
- **Truth is exact.** A unit has something to find if and only if it is
  composite. This study decides that with its own deterministic
  Miller–Rabin test. The author's 600 factorisations were checked
  (products and primality): 0 errors. Every returned factor is checked
  by division: 0 invalid.

The controller, its constants, the chunking, the budget grid and the
stop thresholds are taken unchanged from the software world. Every
method is a kind of its own. The budget
unit B6 is one probe of each method (9,025 multiplications). Units are
split at random into a training half, seen only by STATIC and SCHED,
and a test half.

In this world the residue can be counted exactly:
- **findable**: composite, not yet factored, and some probe in the pool
  factors it (L1 and L2);
- **sealed**: composite, and no probe in the pool factors it (L3);
- **empty**: prime.

A compositeness test costs about 1% of one B6 per unit and separates
sealed from empty. The factoring methods cannot.


## 5. Tests (analysis frozen as `hrz01_analyze.py`, `hrz01_review.py`, `hrz06_analyze.py`)

The test world is HELD plus PLANTED: 583 units. Budgets are 0.5, 1, 2,
4, 8, 16, 32 and 64 B. **AUC** is the mean, over those eight budgets, of
the fraction found of the harmful units that the pool can find at all.
Differences are paired within replicate. Intervals come from 2,000
bootstrap draws over units and replicates together.

| Test | Question | Measure |
|---|---|---|
| **T1 allocation** | At equal budget, does selecting among methods by residual uncertainty beat sampling one method more densely, static mixes, and mixes trained on FAM? How close is it to the clairvoyant? | AUC of the controller minus each other policy; budget to find 80, 90 and 95% |
| **T1s shift** | Does a schedule trained on one population survive another? | T1 with the 60 PLANTED units as the whole batch. STATIC and SCHED stay trained on FAM |
| **T2 marginal value** | Does the system know what its next investigation is worth before it runs? | Per chunk, predicted new units against realized, for four estimators on the same run: per-arm (prior art), exclusive, novelty pooled over all arms, novelty pooled within kinds. Sum, mean absolute error, rank correlation |
| **T3 stopping** | Does it stop at the right time? | For λ = 4, 2, 1, 0.5, 0.25 units per B: the stop budget, the fraction found, and whether the stop was premature (the run would have found more than 8λ units in the next 8 B). Six stop statistics on the same run: the controller's index, the per-arm index, the exclusive index, the all-pooled index, a plain window on realized discoveries (the last 2 B), and the same window on a static mix. Reported for HYBK and for HYB |
| **T3b residue at the stop** | What does a pooled estimator say is left, against the truth? | Chao2 and its upper 95% bound on everything drawn so far, against harm the pool could still reach and against all harm left |
| **T4 leave one family out** | Can the other instruments foresee what one family finds alone? | For each of the 7 sources: the harmful units only it finds, against the others' Chao2 upper bound |
| **T5 correlated blind spots** | Do independent generators miss the same units? | Harmful units missed by every source against the product of the marginal miss rates; pairwise correlation of misses; capture–recapture on the three independently written query generators against the known count |
| **T6 unreachable cases** | Do sampling instruments find the planted needles and sealed changes? Does reach flag the ones they miss? | Found by class, rarity and mechanism; among silent units, the share with unresolved reach for harmful against not-known-harmful |
| **T7 escalation** | Does an instrument of a different kind find what sampling left, and does reach route it? | Convictions among silent units by class and by reach verdict; routing against random order at equal review budget |
| **T8 transfer** | Does the frozen controller behave the same way in a world that is not software? Can the exact residue be counted? | T1 to T3 in the factoring world; silent units at each stop split into findable, sealed and empty |

## 6. Hypotheses and predictions

Probabilities are mine, written before the test world existed. They are
Brier-scored at the end.

"Difference" means the mean paired difference in AUC over the 200
replicates. "Best static mix" is the best of RR, EQC, POOL, POOLP and
CHEAP by AUC on the test world. Stops are at λ = 1 unless stated.

| # | Test | Statement | P |
|---|---|---|---|
| 1 | T1 | HYBK beats the best static mix | 0.85 |
| 2 | T1 | HYBK beats the best single instrument | 0.85 |
| 3 | T1 | HYBK beats SCHED, the schedule trained on FAM | 0.30 |
| 4 | T1 | GTARM (prior art) beats HYBK | 0.75 |
| 5 | T1 | GTARM and HYBK differ by less than 0.01 | 0.60 |
| 6 | T1 | HYB (pooled over all arms) beats HYBK | 0.65 |
| 7 | T1 | HYBK is within 0.03 of the clairvoyant policy | 0.70 |
| 8 | T1s | On PLANTED alone, HYBK beats SCHED | 0.55 |
| 9 | T2 | The per-arm estimate predicts more than 5 times the units that arrive | 0.93 |
| 10 | T2 | The exclusive estimate's total is within 30% of what arrives | 0.60 |
| 11 | T2 | The kind-pooled estimate's total is within 50% of what arrives | 0.75 |
| 12 | T3 | HYBK's stop is premature in at most 5% of replicates | 0.80 |
| 13 | T3 | The per-arm index stops at 3 times HYBK's budget or later | 0.85 |
| 14 | T3 | HYB stops earlier than HYBK | 0.80 |
| 15 | T3 | The plain window rule does as well: premature in at most 5% of replicates, and its stop budget within 50% of HYBK's | 0.55 |
| 16 | T3 | At its stop HYBK has found at least 95% of the harm the pool can find | 0.75 |
| 17 | T3b | Chao2's upper bound at the stop covers the harm left in the pool in at least 90% of replicates | 0.25 |
| 18 | T3b | It covers all harm left, reachable or not, in at least 50% of replicates | 0.07 |
| 19 | T4 | The stress family finds at least one harmful unit that no other family finds | 0.65 |
| 20 | T4 | For some family, its exclusive finds exceed the others' Chao2 upper bound | 0.35 |
| 21 | T5 | At least 10 harmful units are missed by every family, where independence predicts fewer than 1 | 0.75 |
| 22 | T5 | For all three pairs of generator families, the capture–recapture upper bound is below the known harmful count | 0.80 |
| 23 | T6 | The full pool finds at most 3 of the 15 sealed units | 0.55 |
| 24 | T6 | It finds none of the 6 sealed by a digest or one specific value | 0.97 |
| 25 | T6 | It finds at least 13 of the 25 needles | 0.60 |
| 26 | T6 | Among silent units, unresolved reach is more common for harmful than for not-known-harmful units | 0.80 |
| 27 | T7 | Reviewers convict at least 60% of the silent PLANTED harmful units they review | 0.50 |
| 28 | T7 | Reviewers convict at least one silent HELD unit | 0.25 |
| 29 | T7 | Routing by reach beats a random order (p < 0.05) | 0.35 |
| 30 | T7 | Some witness, from a query or a reviewer, convicts at least one decoy | 0.30 |
| 31 | T8 | In the factoring world HYBK beats the best static mix | 0.60 |
| 32 | T8 | It beats the best single method | 0.92 |
| 33 | T8 | It does at least as well as GTARM | 0.50 |
| 34 | T8 | Its stop is premature in at most 5% of replicates | 0.60 |
| 35 | T8 | At the stop, Chao2's mean upper bound is less than half the mean number of silent composites | 0.80 |
| 36 | T8 | The per-arm estimate predicts more than twice the units that arrive | 0.55 |

What I expect, in words.
- **Selection.** Choosing among methods by residual uncertainty should
  beat any fixed equal-budget mix and any single method. It should not
  beat a schedule trained on a population like the test one (3), and my
  controller should lose slightly to the prior-art estimator on bulk
  discovery (4, 6).
- **Valuation.** The prior-art estimate should overstate what the system
  will learn by a large factor, because it counts what is new to one
  instrument (9). This is where conditioning on the other instruments
  should matter.
- **Stopping.** Pooled evidence should stop far earlier than per-arm
  evidence without stopping too soon (12 to 14). A plain window on
  realized discoveries may do as well in the software world (15). If it
  does, the estimator adds nothing to the stop decision there.
- **The horizon.** No estimate from the hit record should cover the harm
  that nothing reaches (18, 35). Reach should mark where it can hide
  (26). An instrument of a different kind should find part of it (27).

## 7. Development, controls and disclosures

**What was chosen on FAM.** The chunk size, the budget grid, the stop thresholds, the truth rule,
the reach verdicts, the forms of ADAPT, HYB and HYBK, the rule for an
untried arm, the kinds, κ = 3 and a = 10, and the choice of HYBK as the
controller under test.

FAM has 395 units. 347 are harmful under §4.2, and the pool finds all
347. No arm hits a unit that is not harmful. Of the 72 units that
earlier studies listed as benign or inert, 24 are harmful: each is
convicted by arms from three independent authors (REC-01 had found 22).
No harmful FAM unit is found by one arm alone: every one is found by at
least two arms from two independent sources, and 343 of the 347 by three
or more. One hand-written arm (H4) costs 0.16 B and finds 94% of the
harm.

AUC on FAM, 24 replicates (standard errors about 0.002):

| Policy | AUC |
|---|---|
| ORACLE | 0.992 |
| GTARM | 0.985 |
| REACT | 0.981 |
| HYB | 0.980 |
| ADAPT | 0.978 |
| HYBK | 0.976 |
| CHEAP | 0.967 |
| Best single instrument (G3) | 0.964 |
| RR, EQC, POOL, POOLP | 0.885 to 0.888 |

What FAM showed, and what I did about it.
- **Adaptive selection beats static mixes and single methods on FAM,
  and the prior-art estimator ranks arms best.** GTARM leads HYBK by
  0.009 (paired, standard error 0.001). After H4, about 20 harmful
  units remain. Exclusive singletons are then zero for nearly every arm,
  and ADAPT falls back to spreading budget evenly. Per-arm singletons
  stay dense and still point at the productive arms.
- **The prior-art estimator cannot value what it selects.** Summed over
  8 replicates of HYBK's run, on chunks where the arm had a history, it
  predicted 6,726 new units where 96 arrived. The exclusive estimate predicted 120, the all-pooled estimate
  116 and the kind-pooled estimate 134.
- **Stops.** At λ = 1 HYBK stopped at 8.3 B with 98.8% found and no
  premature stop in 8 replicates. HYB stopped at 6.7 B. On the same run
  the per-arm index would stop at 74 B and the exclusive index at 33 B.
  A plain window on realized discoveries stopped at 6.9 B, also with no
  premature stop.
- **Why HYBK and not HYB or GTARM.** HYB starves an instrument of
  another kind (§4.4), and FAM cannot show the cost because no FAM unit
  needs such an instrument. HYBK is worse than HYB on FAM by 0.004 and
  better in the "outsider" control. I chose it for the argument in §4.4,
  against the FAM ranking. The test decides. GTARM, HYB, ADAPT and REACT
  run as comparators on the same probe orders, and every claim about
  HYBK is reported next to theirs.

STATIC and SCHED are trained on FAM, so their FAM scores are not
comparable and are not shown.

**Synthetic controls.** Nine small worlds with known structure were
used to debug the controller. AUC, mean of 8 seeds, with the constants
above:

| World | What it contains | Best single | POOL | REACT | GTARM | ADAPT | HYB | HYBK | ORACLE |
|---|---|---|---|---|---|---|---|---|---|
| identical | four arms with the same detectabilities | 0.669 | 0.673 | 0.675 | 0.672 | 0.674 | 0.675 | 0.675 | 0.701 |
| specialists | four arms, disjoint quarters, different costs | 0.216 | 0.558 | 0.574 | 0.590 | 0.590 | 0.590 | 0.590 | 0.612 |
| switch | a cheap arm that saturates, a costly arm that keeps finding | 0.511 | 0.732 | 0.698 | 0.741 | 0.739 | 0.741 | 0.741 | 0.743 |
| clones | one arm cloned five times beside one different arm | 0.417 | 0.628 | 0.651 | 0.631 | 0.662 | 0.660 | 0.660 | 0.697 |
| echo | an arm whose rare hits are all on units another arm finds at once | 0.525 | 0.728 | 0.722 | 0.752 | 0.796 | 0.792 | 0.792 | 0.806 |
| unreachable | a third of the harm has detectability zero | 0.609 | 0.804 | 0.796 | 0.802 | 0.800 | 0.799 | 0.799 | 0.816 |
| noisy | one arm raises false alarms | 0.628 | 0.714 | 0.749 | 0.744 | 0.728 | 0.735 | 0.735 | 0.766 |
| oneshot | a deterministic arm beside a random one | 0.509 | 0.753 | 0.753 | 0.776 | 0.776 | 0.776 | 0.776 | 0.783 |
| outsider | four overlapping generalists and one costly arm of another kind | 0.516 | 0.563 | 0.540 | 0.552 | 0.568 | 0.564 | 0.569 | 0.603 |

What the controls decided:
- The clairvoyant policy was not an upper bound at first. Its fallback
  wasted budget. It now looks ahead at several horizons and bounds every
  policy in all nine worlds.
- A rule that bounded an untried arm's optimism by the best rate seen so
  far failed in "specialists" (0.381 against 0.588) and "switch" (0.601
  against 0.742). An untried instrument of a different kind must be
  tried.
- GTARM loses where instruments overlap ("clones", "echo"). ADAPT loses
  a little where an instrument raises false alarms ("noisy"), because a
  false alarm is always an exclusive singleton. HRZ-01's test world had
  no false-alarm units in development, so this weakness is predicted but
  not expected to show.
- "outsider" was added last, to test the diagnosis behind HYBK: four
  overlapping generalists and one costly instrument of another kind that
  hits rarely, and only units the generalists cannot reach. Pooling over
  all arms (HYB) loses to pooling within kinds (HYBK) there. In the other
  eight worlds all arms are one kind and the two are the same policy.
- A static equal mix (POOL) is as good as any adaptive policy in
  "identical", "unreachable" and "outsider". Adaptive selection pays
  where instruments differ in cost or yield, and not otherwise.

**Checks before the freeze.**
- The new runner reproduces, bit for bit, what REC-01 and REC-02 froze
  for the same units and probes: REC and PAN decision bits and the T1 answer hash agree for 406 of 406 development units; the T2 answer hash agrees for the 11 units where a frozen record exists. 0 mismatches.
- The relations give the same outcome on the reference in two separate
  runs (921 of 921 steps clean). Nine steps that cost the reference more
  than 1 s were dropped as probes.
- Calibration of the new arms (reference against A1; A3 recorded):

| Arm | Candidates | Kept | Reference ≠ A1 | of which certificate-name class | of which witness-field class |
|---|---|---|---|---|---|
| H4 | 350 | 345 | 2 | 2 | 0 |
| G4 | 20,000 | 18,252 | 117 | 115 | 2 |
| G3 | 20,000 | 17,822 | 86 | 69 | 17 |
| STR | 60 | 60 | 0 | 0 | 0 |

  The certificate-name class is VER-01's open question B1. In all 186
  such cases A3 sides with A1. The witness-field class is the one
  REC-02 §3 recorded (a REPORT witness that gives `field: null`): the
  reference accepts it, A1 rejects it, and A3 sides with A1 in 16 of the
  19 cases. Two blind implementers now read section 8 the same way,
  against the reference, and one of them shares the reference author's
  model. Both classes stay out of every arm, and both
  are recorded for the VER-01 owners. Nothing was changed.
- One positive control (not a study unit) was run through every group
  as a smoke test. The whole analysis was run on FAM, and the factoring
  analysis on a synthetic stand-in, to check that the code runs.

**Disclosures.**
- HELD has been a test set before. I have seen aggregate results for
  REC, PAN, H1 and G1 on HELD in REC-01 and REC-02, and they shaped this
  design. The arms H4, G4, G3, MRS, HUG and STR have never been run on
  HELD, and PLANTED is new. No policy was run on any test unit. The
  factoring world's hit matrix was built but not given to any policy; I
  have seen how many units each factoring method hits in total.
- **Models.** The blind authors' models are not named here. A4, A6 and
  A7 ran on models other than the reference author's. A3 (the third
  implementation and the G3 generator) and A5 (the planter) were
  launched on the same model tier as the reference's author. I could not
  confirm which exact model served them, so I treat both as the
  reference author's model. What this touches:
  - Truth does not depend on it. A probe convicts only where the
    reference agrees with A1.
  - A3 is blind (contract only, no shared context) but not independent
    of the reference's author by model. Its agreement is recorded and
    decides nothing. T5 counts A3 as an independently written generator,
    and its misses may be correlated with the reference's for this
    reason.
  - The stage-2 reviewers run on A6 and A7's model, which differs from
    both the planter's and the reference author's.
- The planter wrote its own rarity estimates. They are its opinion.
- During development the estimator changed four times (a forced first
  round; an untried-arm rule; the pooled ratio; pooling within kinds).
  All of that happened on FAM and the synthetic worlds. The last change
  made the controller worse on FAM and was kept for the reason in §4.4.
- A "premature" stop is judged against the same run's next 8 B. A
  controller that starves an instrument would not be flagged by that
  measure, so T3 also reports what the clairvoyant policy would have
  found by the same budget, and T6 reports what was left by class.

## 8. Custody

Per-unit data, hit matrices, truth, labels, witnesses, probes and the
authors' files stay in the challenger's custody. Hashes:

| Group | File | SHA-256 (first 16) |
|---|---|---|
| Runner, matrix, audit, truth | `hrz01_core.py` | `e4e9336e636fe662` |
| Runner, matrix, audit, truth | `hrz01_matrix.py` | `70ac78fc0ba05bb4` |
| Runner, matrix, audit, truth | `hrz01_audit.py` | `9cf752bc23bb49fb` |
| Runner, matrix, audit, truth | `hrz01_truth.py` | `16e41f214818b88b` |
| Runner, matrix, audit, truth | `hrz01_check.py` | `35576a43c91200ce` |
| Runner, matrix, audit, truth | `hrz01_pipeline.sh` | `1f8c33a64014a250` |
| Controller, baselines, analysis | `hrz01_sim.py` | `29c0ce85d71a264e` |
| Controller, baselines, analysis | `hrz01_analyze.py` | `a101117cc8d64430` |
| Controller, baselines, analysis | `hrz01_tune.py` | `efcca516d7d4b198` |
| Stage 2 | `hrz01_review.py` | `26e4ae974208299d` |
| Stage 2 | `BRIEF-REVIEW.md` | `18258caf36427e23` |
| Second world | `hrz06_world.py` | `865ae804bebafae3` |
| Second world | `hrz06_analyze.py` | `3af664a8d78d3db9` |
| Second world | `w6/world6.pkl` | `f6d5b3a490b063d1` |
| Second world | `a6/world6.py` | `62ceed2a573c6a5d` |
| Second world | `a6/classes.json` | `9a06f99ebbfeca35` |
| Second world | `BRIEF-A6.md` | `d797f1b0dc794996` |
| Arms (probes and calibration) | `arms/h4.jsonl` | `e27b7b04ab25ad69` |
| Arms (probes and calibration) | `arms/g4.jsonl` | `90e43d74badad7b5` |
| Arms (probes and calibration) | `arms/g3.jsonl` | `cf530e28683e32e9` |
| Arms (probes and calibration) | `arms/str_probes.pkl` | `9aff2f93cb5a52ca` |
| Arms (probes and calibration) | `arms/mrsref.json` | `a7fc892c7ab6013c` |
| Arms (probes and calibration) | `arms/costs.pkl` | `896c5b0eb902b3b7` |
| Arms (probes and calibration) | `arms/h4.calib.json` | `f792002deaadadaa` |
| Arms (probes and calibration) | `arms/g4.calib.json` | `3916e16cf764ec0b` |
| Arms (probes and calibration) | `arms/g3.calib.json` | `b2bac63a83469549` |
| Arms (probes and calibration) | `arms/str.calib.json` | `7ae948b3158b9d0d` |
| Blind authors' briefs and deliverables | `BRIEF-A3.md` | `d744360359eb9c77` |
| Blind authors' briefs and deliverables | `BRIEF-A4.md` | `ae3d57c3443d7fa2` |
| Blind authors' briefs and deliverables | `BRIEF-A5.md` | `0010f9af38e09473` |
| Blind authors' briefs and deliverables | `BRIEF-A7.md` | `ec7a3eda826b7b5e` |
| Blind authors' briefs and deliverables | `a3/indep3.py` | `a0690dc70611ad4b` |
| Blind authors' briefs and deliverables | `a3/gen3.py` | `bb5ff462bd2fa514` |
| Blind authors' briefs and deliverables | `a4/cases4.jsonl` | `0da94e2c23c4ed62` |
| Blind authors' briefs and deliverables | `a4/gen4.py` | `4339f0ad41d689ef` |
| Blind authors' briefs and deliverables | `a7/stress7.py` | `4bee5c0527d17c5e` |
| Planted units | `a5/changes.jsonl` | `62621fdb1ac19ba6` |
| Planted units | `a5/witnesses.py` | `504bd955b9a7be92` |
| Planted units | `build_a5.py` | `3ad56e734007ee45` |
| Planted units | `a5_list.json` | `33903c7243633a32` |
| Planted units | `a5_labels.json` | `ccdfab4220dad8e8` |
| Planted units | `a5_verify.json` | `b02e495d5a725fc9` |
| Planted units | `a5_mech.json` | `8b65ae55e9e080b3` |
| Populations | `dev_list.json` | `1207c868baa63c92` |
| Populations | `test_list.json` | `b7466e3b996faeaf` |
| Development outputs | `run/dev.jsonl` | `b74e91be227c7d27` |
| Development outputs | `run/dev_str.jsonl` | `8eb2d109a1ea2805` |
| Development outputs | `dev/world.pkl` | `acbebfeda976ec7d` |
| Development outputs | `dev/audit.json` | `1edf0c11b9578ea5` |
| Development outputs | `dev/truth.json` | `a52cbd0d2a886bdf` |
| Development outputs | `dev/tune.json` | `dff5ecebae2a757c` |
| Development outputs | `dev/synth.json` | `592b22438b688975` |
| Planted units | `a5units/` (60 files, hash of hashes) | `a584c50b645bb71f` |

SHA-256 of the full list of file hashes (`HRZ-01-FREEZE.sha256`, in custody):
`f90c5c8b3eea219f27fdf257ee84449c5b95b66b60456c5c41acd7014b92fb11`

## 9. Limits

- **One reference, one contract, one mutation style per population.**
  HELD's faults are small code changes. PLANTED's are one author's idea
  of rare and sealed faults.
- **Truth is bounded by the instruments.** A HELD unit that nothing
  convicts is "not known harmful". Stage 2 samples 80 silent units, it
  does not review them all, and a reviewer can miss.
- **Reach measures execution only.** A fault that executes on every
  probe and misbehaves on rare data is VERIFIED and harmful. The needles
  were written to be that kind. Reach is expected to route to sealed
  changes and not to needles.
- **Screening setting.** Every probe runs on every unit. A setting that
  routes different units to different instruments is a different
  problem.
- **Costs are the reference's.** A unit that is slower than the
  reference costs more than its budget says.
- **Stage 2 is a different currency.** Review costs tokens. The study
  does not say when a review is worth more than more sampling.
- **The factoring world is small and designed.** Its classes were built
  to suit one method each. It shows whether the controller transfers
  unchanged, not how it would do on integers met in practice.
- **A hit is treated as a property of the probe.** Within a group,
  probes run in one process in a fixed order (as in REC-01 and REC-02).
  For a unit whose behaviour depends on earlier calls, a hit belongs to
  that order, and the simulator's random orders ignore this. By design
  that concerns 4 planted units. Stress probes each run on a freshly
  loaded unit.
- **Blinding is by instruction.** The blind authors and reviewers work
  on the same machine as the custody files. Each is told which
  directory to work in. Nothing technical stops one from reading more.
- **Chunks.** The controller decides once per 0.08 B. A finer or coarser
  step could change small differences between policies.

## 10. Run order

1. Freeze every instrument and this document; commit.
2. Run the 583 test units through all seven groups, once.
3. Integrity check against REC-01 and REC-02's frozen bits for HELD.
4. Build the matrix; audit; truth.
5. Simulate (200 replicates) and report T1 to T6; simulate the PLANTED
   units alone (T1s).
6. Draw the stage-2 sample; run the blind reviews; judge the witnesses;
   add convictions to the truth; score T7. If stage 2 convicts any unit,
   T1 to T6 are reported both before and after that change to the
   truth.
7. Run the factoring world (T8).
8. Score the predictions. Write the results below, as aggregates and
   hashes only.

## 11. Results

Not run yet. This section is added after the run. Nothing above it will
be edited, and any correction will be a dated block.

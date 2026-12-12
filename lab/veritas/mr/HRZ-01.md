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

## 11. Results (2026-12-11)

At the freeze (commit 2c10b450) this section read "Not run yet". Nothing
above it has been edited, and any correction will be a dated block.

Everything was run once, in the order of §10. Only aggregates and
hashes appear here.

### 11.1 Run, integrity and truth

- All 583 units completed: 0 timeouts, 0 runner errors. 2 units fail to
  load and count as hit on every probe, as in REC-01.
- The freeze list was re-checked after the run: every file matches.
- Integrity: for the 521 HELD units that load, the replay, panel and
  both A1 bit sets are identical to REC-01 and REC-02's frozen bits
  (0 mismatches).
- Units hit: REC 246, PAN 320, H1 360, G1 344, H4 312, G4 309, G3 372,
  MRS 256, HUG 47, STR 172. In all, 403 of 583 units are hit by some
  probe and 180 are silent.
- Audit: 2 units were hit by the replay or panel and by no calibrated
  query. One is confirmed. The other cannot be judged and counts as a
  false alarm. One further unit is hit by the relations alone, which
  convicts nothing. So the pool raises 2 false alarms in 583 units.
- **Truth before stage 2: 422 harmful.** 400 by a calibrated query, 1 by
  audit alone, 21 PLANTED units by the planter's verified witness alone.
- **Truth after stage 2: 428 harmful** (§11.7 adds 6). The pool can find
  401 of them at full depth.

**Not anticipated.** FAM was selected in earlier studies as faults that
the example suite and the relations miss. On the test world those arms
hit far more: the relations hit 256 of 583 units, against 16 of 406 in
development, and the replay 246 against 112. Schedules trained on FAM
therefore give those arms no early share. T1s was meant to probe a
shifted population; the main test is shifted too. That bears on
prediction 3.

### 11.2 T1: allocation at equal budget

AUC is the mean share found of the 401 findable harmful units over the
eight budgets. 200 replicates.

| Policy | AUC [95% over replicates] | Found at 1 B | 4 B | 16 B | 64 B | B to 90% | B to 95% |
|---|---|---|---|---|---|---|---|
| ORACLE (clairvoyant) | 0.935 [0.926, 0.945] | 0.883 | 0.935 | 0.971 | 0.996 | 1.5 | 6.2 |
| GTARM (per-arm Good–Turing, prior art) | 0.910 [0.897, 0.925] | 0.857 | 0.905 | 0.955 | 0.982 | 3.5 | 12.6 |
| REACT (realized rate, no estimator) | 0.907 [0.891, 0.921] | 0.845 | 0.901 | 0.952 | 0.981 | 3.8 | 13.2 |
| HYB (novelty pooled over all arms) | 0.903 [0.883, 0.918] | 0.832 | 0.899 | 0.951 | 0.983 | 3.8 | 13.2 |
| **HYBK (registered primary)** | **0.901 [0.881, 0.917]** | 0.821 | 0.902 | 0.950 | 0.982 | 3.5 | 13.7 |
| ADAPT (exclusive singletons) | 0.899 [0.881, 0.916] | 0.821 | 0.896 | 0.952 | 0.983 | 3.9 | 12.9 |
| CHEAP (cheapest arm first) | 0.898 [0.894, 0.903] | 0.825 | 0.901 | 0.928 | 0.973 | 3.7 | 30.1 |
| Best single instrument (G3) | 0.885 [0.875, 0.894] | 0.833 | 0.904 | 0.928 | 0.928 | – | – |
| SCHED (schedule trained on FAM) | 0.875 [0.848, 0.904] | 0.819 | 0.866 | 0.890 | 0.973 | 20.4 | 47.0 |
| STATIC (mix trained on FAM) | 0.843 [0.670, 0.916] | 0.672 | 0.900 | 0.940 | 0.966 | 3.7 | 26.1 |
| EQC (equal cost) | 0.819 [0.650, 0.898] | 0.655 | 0.843 | 0.920 | 0.980 | 5.2 | 20.4 |
| POOLP | 0.817 [0.651, 0.902] | 0.655 | 0.839 | 0.918 | 0.977 | 5.7 | 20.8 |
| RR (round robin) | 0.812 [0.649, 0.894] | 0.655 | 0.842 | 0.901 | 0.973 | 6.5 | 34.7 |
| POOL (one shuffled pool) | 0.810 [0.648, 0.891] | 0.655 | 0.824 | 0.901 | 0.978 | 6.9 | 30.0 |

| HYBK minus | Mean | 95% (units and replicates) | Replicates with HYBK ahead |
|---|---|---|---|
| RR, EQC, POOL, POOLP | +0.082 to +0.091 | every interval above +0.071 | 100% |
| CHEAP, the best static mix | +0.0026 | [−0.0077, +0.0132] | 66% |
| Best single instrument | +0.0163 | [+0.0045, +0.0285] | 91% |
| STATIC | +0.0581 | [+0.0452, +0.0714] | 70% |
| SCHED | +0.0258 | [+0.0160, +0.0359] | 98% |
| REACT | −0.0056 | [−0.0074, −0.0038] | 15% |
| GTARM | −0.0089 | [−0.0107, −0.0071] | 6% |
| HYB | −0.0022 | [−0.0031, −0.0015] | 29% |
| ORACLE | −0.0339 | [−0.0392, −0.0288] | 0% |

- **Choosing among methods as evidence arrives beats spreading the
  budget evenly.** Every adaptive policy reaches 95% of the findable
  harm in 12.6 to 13.7 B. The even mixes need 20 to 35 B.
- **It does not beat the cheapest-first order on AUC.** The difference
  is +0.003 and its interval spans zero. Cheapest-first falls behind
  only late: it needs 30.1 B for 95%.
- **My controller is not the best adaptive policy.** The prior-art
  per-arm estimator beats it by 0.009, and a rule with no estimator at
  all (follow the realized discovery rate) beats it by 0.006. Pooling
  novelty across instruments bought nothing for allocation.
- **The schedule trained on FAM lost** by 0.026, because the test
  population differs from FAM (§11.1).
- On the 60 PLANTED units alone (T1s; 20 findable harmful units, wide
  intervals): HYBK 0.828, GTARM 0.849, SCHED 0.815, cheapest-first
  0.826. HYBK minus SCHED is +0.014 [−0.022, +0.055]. HYBK minus GTARM
  is −0.020 [−0.033, −0.010].

### 11.3 T2: what the next investigation is worth

Per chunk, each estimator predicts how many new units will arrive. The
table sums predictions and arrivals over all chunks after each arm's
first, on the HYBK run.

| World | Arrived | Per-arm (prior art) | Exclusive (controller) | Pooled over all arms | Pooled within kinds |
|---|---|---|---|---|---|
| Software | 12,138 | 232,303 (19.1×) | 14,715 (1.21×) | 13,419 (1.11×) | 14,080 (1.16×) |
| Factoring | 23,239 | 55,986 (2.41×) | 25,945 (1.12×) | 25,426 (1.09×) | 27,143 (1.17×) |

- **The per-arm estimate overstates what the system will learn by 19
  times in the software world and 2.4 times in the factoring world.**
  It counts what is new to one instrument. Most of that is already
  known to another.
- The three estimators that condition on the other instruments are
  within 9 to 21% of what arrives, all on the high side.
- They are calibrated in total and weak per chunk. Rank correlation
  with what arrives is 0.06 (software) and 0.10 (factoring). In the
  software world the four lowest deciles predict almost nothing and
  receive 0.016 to 0.021 units per chunk.

Allocation needs only an ordering of the arms, and a common
overstatement does not change an ordering. That is why the per-arm
estimator wins T1 and fails T2.

### 11.4 T3: stopping

HYBK stops when its best index falls below λ new units per B. A stop is
premature if the same run would have found more than 8λ units in the
next 8 B.

| World | λ | Stop (B) | Findable harm found | Realized rate in the next 8 B | Premature | Per-arm index stops at (B) | Plain window: stop (B), premature |
|---|---|---|---|---|---|---|---|
| Software | 4 | 7.1 | 92.0% | 1.51 | 0% | 78.4 | 6.3, 6% |
| Software | 2 | 9.2 | 93.1% | 1.11 | 5.5% | 101.0 | 8.2, 19.5% |
| Software | **1** | **12.5** | **94.3%** | **0.80** | **25%** | **122.3** | 11.0, 39.5% |
| Software | 0.5 | 17.1 | 95.3% | 0.55 | 42% | 139.3 | 14.4, 57.5% |
| Software | 0.25 | 24.3 | 96.2% | 0.32 | 40% | 143.0 | 14.4, 81% |
| Factoring | 4 | 14.3 | 59.6% | 1.28 | 0% | 258.8 (never in 21%) | 6.0, 0% |
| Factoring | 2 | 30.2 | 68.5% | 0.77 | 1% | never in 96% | 8.8, 30.5% |
| Factoring | **1** | **59.8** | **77.6%** | **0.39** | **0.5%** | never | 13.2, 65% |
| Factoring | 0.5 | 120.3 | 86.6% | 0.23 | 4% | never | 18.9, 86% |
| Factoring | 0.25 | 215.8 | 96.4% | 0.10 | 7.5% | never | 18.9, 97.5% |

The pool costs 167 B in the software world and 400 B in the factoring
world.

- **Evidence pooled across instruments stops about ten times earlier
  than per-arm evidence.** At λ = 1 in the software world: 12.5 B
  against 122.3 B. In the factoring world the per-arm index never falls
  below 1 at all.
- **The stop is not reliably safe in the software world.** At λ = 1 it
  is premature in 25% of replicates. I predicted at most 5%. On average
  the run would have found 0.80 units per B over the next 8 B, which is
  below λ, but in a quarter of replicates it found more than 1.
- **In the factoring world the same constants are conservative.** At
  λ = 1 the realized rate after the stop is 0.39 and 0.5% of stops are
  premature.
- **The plain window rule is worse in both worlds.** It stops a little
  earlier and is premature far more often.
- With HYB as the controller the picture is the same: at λ = 1 it stops
  at 12.3 B and is premature in 30% of replicates.

### 11.5 T3b, T4, T5: what the hit record says is left

**At the stop (software, λ = 1).** 23.0 findable harmful units are
still unfound on average. Chao2 on everything drawn so far says 9.9
unseen, upper bound 36.7.
- The upper bound covers the findable remainder in 65.5% of replicates.
  A 95% bound should cover it in about 95%.
- It covers all harm left, reachable or not, in 20% of replicates (24%
  on the truth before stage 2).
- In the factoring world at λ = 1: 44.7 findable composites are left,
  Chao2's upper bound is 46.4, and it covers them in 46.5% of
  replicates.

**At full depth (all 83,714 probes).**

| Estimate of harm not yet seen | Value |
|---|---|
| Chao2 on the whole pool (8 units hit once, 9 hit twice) | 3.6, upper bound 17.0 |
| Independence across the seven sources | 0.03 |
| Capture–recapture on pairs of the three independent query generators: upper bounds on the total | 393.9, 401.5, 375.1 |
| **Known: harmful units that no probe hits** | **27** (21 PLANTED, 6 found by review in a random sample of 41) |
| **Known total of harmful units** | **428** |

- Every estimate computed from the hit record is far below what is
  known to be there. The capture–recapture upper bounds are all below
  the known total.
- Misses are correlated across sources: mean pairwise φ is 0.43. The
  highest is between the two blind generator authors (0.73).

**Leave one family out (T4).** No family's exclusive finds exceed the
upper bound that the other six families' hits gave.

| Family left out | Harmful units only it finds | Others' Chao2: unseen, upper bound |
|---|---|---|
| A1 | 10 | 8.6, 33.8 |
| A3 | 2 | 6.6, 24.6 |
| A4 | 1 | 4.1, 18.1 |
| Suite, panel, relations, stress (A7) | 0 each | 3.2 to 8.6, 15.5 to 33.8 |

So inside this pool the hit record did foresee what a further sampling
instrument would add. The stress instrument and the relations, the two
kinds furthest from plain queries, found nothing that the others
missed.

### 11.6 T6: planted faults and reach

| PLANTED class | Units | Found by some probe | Silent |
|---|---|---|---|
| Sealed | 15 | 0 | 15 |
| Needle, rarity 1e-2 | 5 | 5 | 0 |
| Needle, rarity 1e-4 | 16 | 12 | 4 |
| Needle, rarity 1e-6 | 4 | 2 | 2 |
| Decoy (planter's label: harmless) | 20 | 1 | 19 |

- **No probe out of 83,714 hit any sealed unit.** Sampling found 19 of
  the 25 needles.
- One decoy is harmful: query witnesses from three independent families
  convict it. The planter's label was wrong, and a label never
  outweighs a witness.
- Reach among the 180 silent units, on the final truth: reach is
  unresolved (PARTIAL, NOT_REACHED or UNMEASURABLE) for 15 of the 27
  harmful units and for 32 of the 153 not known to be harmful. Before
  stage 2 the counts were 15 of 21 and 32 of 159.
- 14 of the 15 sealed units have PARTIAL reach: a branch of the change
  never ran. 5 of the 6 silent needles have VERIFIED reach, as §9 said
  they would.

**The ledger at the stop** (λ = 1, mean of 20 replicates, stop at
13.5 B of 167 B). Of 583 units, 379 are found and 204 are silent:

| Silent units at the stop | Mean count | Who can resolve them |
|---|---|---|
| Harmful, and more sampling by the same pool finds them | 23 | The same instruments (L1) |
| Harmful, and no probe in the pool ever hits them | 27 | Only another kind of instrument (L3 for this pool) |
| Decoys that no probe hits | 19 | – |
| Not known to be harmful | 135 | Unknown. 134 are never hit: 35 of those were read in stage 2 and not convicted, 99 were not read. 1 is later hit by a false alarm |

### 11.7 T7: an instrument of a different kind

**Sample.** Of the 180 silent units, one has the reference's syntax tree
and was not reviewed. Reviewed: all 39 silent PLANTED units, a simple
random sample of 41 of the 140 other silent units, and 8 units that
some probe had hit, as blinded controls. 88 units in 11 packs, one
blind reviewer per pack, on a model other than the reference author's
and other than the planter's. The reviews used about 1.1 million tokens
in all, as the harness reported.

**Verdicts.** 36 harmful, 50 harmless, 2 unsure. The judge re-ran every
witness on the real unit files.

| | Count |
|---|---|
| Convicted (the unit is wrong where the reference and A1 agree; A3 agrees with A1 in all) | 33 |
| – of which controls | 8 of 8 |
| – of which silent units | **25 of 80** |
| "Harmful" not convicted: the answers differ in shape only, not at the contract level | 2 |
| "Harmful" not convicted: the reference disagrees with A1 and A3, and the unit agrees with them | 1 |

| Silent units reviewed | Convicted | Called harmless | Unsure |
|---|---|---|---|
| Sealed (15) | 13 | 0 | 2 |
| Needles that sampling missed (6) | 6 | 0 | 0 |
| Decoys (18) | 0 | 18 | 0 |
| HELD, random sample (41) | **6** | 32 | 0 (3 not convicted, above) |

- **Reading convicted 19 of the 21 planted harmful units that 83,714
  probes had missed**, and convicted no decoy.
- **The two it did not convict are sealed by a digest of the whole
  input.** In both cases the reviewer reported "unsure", named the
  exact condition, and said it could not construct an input that meets
  it. Those two are known unknowns: the instrument can say what it
  cannot reach. Under the house rule they stay unconvicted by the
  review, since only a computed witness convicts.
- **Reading found natural harm that nothing had flagged.** 6 of the 41
  randomly sampled HELD units are harmful: 14.6%, 95% interval 5.6 to
  29.2%. For the 140 silent HELD units that projects to about 20, exact
  interval 10 to 37.
  - Five of the six are variants of one blind spot: changes to the same
    two statements of the witness search. It is one hole met five times,
    not six separate ones. The interval treats units as independent and
    is not a statement about a wider population.
  - Compare REC-02: a sample ten times denser from the *same* generator
    convicted 5 of 151 cleared units (3.3%). Here an instrument of a
    different kind convicted 6 of 41 units (14.6%) that a much larger
    pool had cleared. Codex's objection to REC-02 (a denser sample of
    the same generator gives only a lower bound) is borne out.
- The single case where the reference disagrees with A1 and A3 belongs
  to the witness-typing class already reported to VER-01's owners. It
  is not a conviction and changes no truth label.

**Routing by reach.**

| Reach verdict | Reviewed | Convicted |
|---|---|---|
| NOT_REACHED | 2 | 0 |
| UNMEASURABLE | 4 | 0 |
| PARTIAL | 21 | 13 |
| VERIFIED | 53 | 12 |

| Convictions among the first k reviews | k = 10 | k = 20 | k = 40 |
|---|---|---|---|
| Registered order (NOT_REACHED, UNMEASURABLE, PARTIAL, VERIFIED) | 2.5 | 8.7 | 15.9 |
| Random order | 3.1 | 6.3 | 12.5 |

- Area under the routed curve 0.578 against 0.506 for a random order;
  permutation p = 0.070. **The registered routing test fails.** The
  order put the six unreached and unmeasurable units first, and none of
  them was convicted.
- Post hoc: PARTIAL against all other verdicts is 13 of 21 against
  12 of 59 (Fisher p = 0.0008). But 12 of those 13 are sealed PLANTED
  units, which the planter built with a branch that never runs.
- **For the natural harm, reach said nothing.** All 6 convicted HELD
  units have VERIFIED reach: the changed code ran on thousands of
  probes. Among reviewed HELD units it is 6 of 34 with VERIFIED reach
  and 0 of 7 with any other verdict (p = 0.57).

### 11.8 T8: the factoring world

300 integers: 241 composite and 59 prime. The eight methods together
factor 200 of the composites. 41 are sealed: no method in the pool
factors them at any depth (39 hard semiprimes and 2 others).

| Policy | AUC [95% over replicates] | B to 90% | B to 95% |
|---|---|---|---|
| ORACLE | 0.554 [0.537, 0.576] | 102 | 146 |
| SCHED (trained on the development integers) | 0.535 [0.517, 0.557] | 127 | 178 |
| HYB | 0.497 [0.479, 0.519] | 161 | 218 |
| ADAPT | 0.496 [0.477, 0.521] | 151 | 202 |
| **HYBK** | **0.492 [0.466, 0.521]** | 149 | 194 |
| GTARM | 0.490 [0.466, 0.516] | 179 | 241 |
| REACT | 0.490 [0.470, 0.511] | 162 | 248 |
| POOLP, POOL, STATIC, EQC, RR | 0.450 to 0.456 | 127 to 185 | 173 to 273 |
| Best single method (one elliptic-curve trial) | 0.372 [0.360, 0.387] | – | – |
| CHEAP | 0.239 [0.223, 0.255] | 321 | 324 |

- HYBK beats the best static mix by 0.036 [0.020, 0.053] and the best
  single method by 0.119 [0.069, 0.172].
- It ties the prior-art estimator: +0.002 [−0.002, +0.006].
- **A schedule trained on integers like the test ones beats every
  online policy**, HYBK by 0.043 [0.031, 0.056]. In the software world
  the trained schedule lost, because its training population differed
  from the test one. Learning the order in advance wins when the past
  resembles the future, and loses when it does not.
- Cheapest-first, which tied the controller in the software world, is
  the worst policy here.
- **The residue at the stop** (λ = 1): 145 integers are silent. 45 are
  composites the pool would still factor, 41 are sealed composites and
  59 are primes with nothing to find. Chao2's upper bound is 46. It
  describes the first group and is blind to the difference between the
  other two.

### 11.9 Predictions

26 of the 36 statements are true. **Mean Brier score 0.204** (always
saying 0.5 scores 0.250). Scoring is mechanical (`hrz01_score.py`,
written after the freeze, mapping each statement to a field of the
frozen reports). The outcomes are the same on the truth before and
after stage 2.

| # | Statement | P | Observed | Outcome | Brier |
|---|---|---|---|---|---|
| 1 | HYBK beats the best static mix | 0.85 | +0.003 | true | 0.022 |
| 2 | HYBK beats the best single instrument | 0.85 | +0.016 | true | 0.022 |
| 3 | HYBK beats SCHED, the schedule trained on FAM | 0.30 | +0.026 | true | 0.490 |
| 4 | GTARM (prior art) beats HYBK | 0.75 | GTARM +0.009 | true | 0.062 |
| 5 | GTARM and HYBK differ by less than 0.01 | 0.60 | 0.009 | true | 0.160 |
| 6 | HYB (pooled over all arms) beats HYBK | 0.65 | HYB +0.002 | true | 0.122 |
| 7 | HYBK is within 0.03 of the clairvoyant policy | 0.70 | gap 0.034 | **false** | 0.490 |
| 8 | On PLANTED alone, HYBK beats SCHED | 0.55 | +0.014 | true | 0.203 |
| 9 | The per-arm estimate predicts more than 5 times the units that arrive | 0.93 | 19.1× | true | 0.005 |
| 10 | The exclusive estimate's total is within 30% of what arrives | 0.60 | 1.21× | true | 0.160 |
| 11 | The kind-pooled estimate's total is within 50% of what arrives | 0.75 | 1.16× | true | 0.062 |
| 12 | HYBK's stop is premature in at most 5% of replicates | 0.80 | 25% | **false** | 0.640 |
| 13 | The per-arm index stops at 3 times HYBK's budget or later | 0.85 | 9.8× | true | 0.022 |
| 14 | HYB stops earlier than HYBK | 0.80 | 12.3 B vs 12.5 B | true | 0.040 |
| 15 | The plain window rule does as well | 0.55 | premature 39.5% | **false** | 0.302 |
| 16 | At its stop HYBK has found at least 95% of the findable harm | 0.75 | 94.3% | **false** | 0.562 |
| 17 | Chao2's upper bound at the stop covers the findable remainder in at least 90% of replicates | 0.25 | 65.5% | **false** | 0.062 |
| 18 | It covers all harm left in at least 50% of replicates | 0.07 | 20% | **false** | 0.005 |
| 19 | The stress family finds a harmful unit that no other family finds | 0.65 | 0 | **false** | 0.422 |
| 20 | Some family's exclusive finds exceed the others' Chao2 upper bound | 0.35 | none | **false** | 0.122 |
| 21 | At least 10 harmful units missed by every family; independence predicts fewer than 1 | 0.75 | 27 vs 0.03 | true | 0.062 |
| 22 | All three capture–recapture upper bounds are below the known count | 0.80 | max 401.5 vs 428 | true | 0.040 |
| 23 | The pool finds at most 3 of the 15 sealed units | 0.55 | 0 of 15 | true | 0.203 |
| 24 | It finds none of the 6 sealed by a digest or one value | 0.97 | 0 of 6 | true | 0.001 |
| 25 | It finds at least 13 of the 25 needles | 0.60 | 19 of 25 | true | 0.160 |
| 26 | Unresolved reach is more common for silent harmful units | 0.80 | 15 of 27 vs 32 of 153 | true | 0.040 |
| 27 | Reviewers convict at least 60% of silent PLANTED harmful units | 0.50 | 19 of 21 | true | 0.250 |
| 28 | Reviewers convict at least one silent HELD unit | 0.25 | 6 of 41 | true | 0.562 |
| 29 | Routing by reach beats a random order (p < 0.05) | 0.35 | p = 0.070 | **false** | 0.122 |
| 30 | Some witness convicts at least one decoy | 0.30 | 1, by query witnesses | true | 0.490 |
| 31 | Factoring: HYBK beats the best static mix | 0.60 | +0.036 | true | 0.160 |
| 32 | Factoring: it beats the best single method | 0.92 | +0.119 | true | 0.006 |
| 33 | Factoring: it does at least as well as GTARM | 0.50 | +0.002 | true | 0.250 |
| 34 | Factoring: premature in at most 5% of replicates | 0.60 | 0.5% | true | 0.160 |
| 35 | Factoring: Chao2's mean upper bound is below half the silent composites | 0.80 | 46.4 vs 42.9 | **false** | 0.640 |
| 36 | Factoring: the per-arm estimate predicts more than twice what arrives | 0.55 | 2.41× | true | 0.203 |

- **Where I was most wrong.** Prediction 12 (the stop is safe) and 35
  (Chao2's bound in the factoring world) at 0.80; 16 (95% found at the
  stop) at 0.75; 7 (within 0.03 of the clairvoyant) at 0.70; and three
  events I thought unlikely that happened: 3 (the trained schedule
  loses), 28 (reviewers convict natural units) and 30 (a decoy is
  convicted).
- By stated probability: of the 12 statements I gave 0.65 to 0.80,
  7 came true (58%). Of the 11 I gave 0.50 to 0.60, 10 came true (91%).
  My confidence carried little information in the middle of the range.

### 11.10 Post hoc

None of this was registered. It was computed after the results were
read.

**Why the stop was premature.** In the 50 premature replicates, the
finds in the 8 B after the stop came mainly from A1's two query arms
(403 of 584) and the relations (86). Across λ the index is not a
calibrated forecast in the software world: the realized rate over the
next 8 B is 0.38 of λ at λ = 4 and 1.28 of λ at λ = 0.25. In the
factoring world it stays between 0.32 and 0.46 of λ.

**Why sampling missed the natural harm.** The reference's witness search
tries candidate witnesses of eleven kinds (counting the two binding
checks as one kind and the report defects as one) and returns the first
valid one. A fault in how one kind is built shows only on an input
where that kind is the *only* valid one. Over the 10,310 witness-search
probes in the pool (from the reference and the probes alone, no unit
involved):

| | Kinds |
|---|---|
| The only valid kind on at least 19 probes | 8 of 11 |
| Valid on 339 to 558 probes, never the only valid kind | 3 of 11 |

All five witness-search convictions in §11.7 are in two of those three
kinds. The code ran on every one of those probes, so reach is VERIFIED,
and it never decided an answer. Three independent generator authors and
the hand-written sets all left the same hole.

This is the gap between executing code and depending on it. It is prior
art under several names: propagation in Voas's PIE model and checked
coverage (both in §3), and the surviving mutant of mutation testing
(R. A. DeMillo, R. J. Lipton and F. G. Sayward, "Hints on test data
selection: help for the practicing programmer", *Computer* 11(4):34–41,
1978). The HELD units are mutants of the reference, so the silent ones
are survivors, and survivors are known to be a mix of harmless changes
and holes in the tests. What this study adds is the comparison in
§11.5: every estimator computed from the hit record put the unseen harm
far below what one read of a random sample found.

**Review as an investigation with a price.** Stage 2 gives both yields
in one place.

| Next investigation | Yield where sampling stopped | Yield when the pool is exhausted | Cost |
|---|---|---|---|
| More sampling | 0.80 new harmful units per B (one B on this batch is about 70 CPU-seconds) | 0 | CPU |
| Reading a silent unit | 0.31 convictions per unit read (0.15 for natural units) | The same | About 12,000 tokens per unit read |

Which is cheaper per find depends on the price of a CPU-second against
a token, which this study does not set. What it shows is the shape:
sampling's yield falls to zero and reading's does not. So the stop
decision is really a decision to change kinds, and both sides of it can
be measured.

### 11.11 What the evidence says

§1 put one claim under test: that a system can manage L1 and L2 from
its own hit record, that it cannot see L3 from that record at all, and
that a cheap measurement of reach tells it where L3 can hide. The first
part holds with qualifications, the second holds, and the third holds
only for the planted faults.

| Question | Answer | Evidence |
|---|---|---|
| Can it choose the most informative next investigation among the methods it has? | Yes, against even mixes and single methods. No better than prior art, and my refinement did not help | §11.2, §11.8 |
| Can it measure what an investigation is worth? | In total, yes, if it conditions on what the other instruments already know. Per-arm estimates overstate by 2.4 to 19 times. Per chunk, weakly | §11.3 |
| Can it decide when to stop? | It stops ten times earlier than per-arm evidence allows. The stop was premature in 25% of software replicates and 0.5% of factoring ones. It is a statement about the instruments in hand | §11.4 |
| Can it estimate what it does not know? | L1: roughly, and Chao2's bound under-covers. L2 within the pool: yes. L3: no. Every hit-record estimate was far below the 27 harmful units that no probe reaches | §11.5 |
| Does reach show where L3 hides? | For the planted sealed faults, yes. For the natural hidden harm, no | §11.6, §11.7 |
| Does an instrument of a different kind find it? | Yes: 19 of 21 planted and 6 of 41 sampled natural units, with no false conviction on 18 decoys. It could name, but not convict, the two faults sealed by a digest | §11.7 |

Four things I take from it.

1. **Selecting needs an ordering; valuing and stopping need a level.**
   A crude estimate that ranks methods correctly is enough to allocate
   a budget, and the prior-art estimator and a plain reactive rule both
   did that at least as well as my controller. The same estimate was
   useless for saying what the next investigation is worth or when to
   stop, because it counts as new what another method already found.
   Pooling evidence across methods repaired the level and left the
   ordering no better.
2. **A stop certifies the instruments, not the world.** At the stop the
   controller had found 94% of what its pool could find. Its estimate
   of the rest was low (9.9 against 23.0) and the upper bound covered
   it in 66% of runs. At full depth the same record said 3.6 harmful
   units were unseen, with an upper bound of 17. 27 are known. A random
   audit projects about 20 natural ones among the 140 silent HELD units
   (interval 10 to 37), 6 of which are among the 27. Nothing computed
   from hits can close that gap, because units that are never hit do
   not enter the computation (§4.6).
3. **The only calibrated estimate of the unreachable came from a random
   audit by a different kind of method.** Reading 41 randomly chosen
   silent units gave a rate, an interval and a list. It also split the
   residue into three parts that call for different actions:
   - convicted: harm with a witness (25 units);
   - known unknown: a named condition that the reader could not meet
     (2 units, both sealed by a digest);
   - unknown: called harmless without proof, or not read.
   This is two-phase (double) sampling, which is prior art. Tenenbein
   (JASA 65(331):1350–1361, 1970) corrects a fallible classifier with a
   subsample checked by a better one. Begg and Greenes (Biometrics
   39(1):207–215, 1983) treat the bias when only selected cases are
   verified, which is why the audit sample here was drawn at random.
4. **Independent authors shared a blind spot that execution coverage
   could not show.** Three query generators written blind by separate
   authors (two of them on models other than the reference author's),
   two hand-written sets and the examples all exercised the same code
   and none made it decide an answer. Misses correlate at 0.43 on
   average across the seven sources. Independence of authorship did not
   give independence of coverage.

**Learned in advance or learned on the fly.** The two worlds disagree
about the trained schedule, and the disagreement is informative. Where
the training population resembled the test one (factoring), a schedule
fixed in advance beat every online policy by 0.04. Where it did not
(software), it lost by 0.03 and needed 47 B to reach 95%. The online
policies stayed within 0.025 to 0.036 of the clairvoyant in software
and within 0.057 to 0.064 in factoring.

### 11.12 Beyond software

These are readings of the result, not further results. Each restates
§2 in the light of what was measured.

- **Scientific discovery.** A field that stops looking when its
  instruments stop finding has measured its instruments. The unseen
  estimates of ecology answer "how much more would these surveys
  find". The factoring world shows the other part exactly: 41
  composites sat silent beside 59 primes, and no count of hits could
  tell them apart. A random sample examined by a method of a different
  kind is what turns that into a number.
- **AI reasoning.** A system that checks its answer by re-deriving it
  with the same kind of reasoning is sampling one instrument more
  densely. Here, independent authors on different models still shared a
  blind spot, and a reader of a different kind found it. Agreement
  among similar checkers should be discounted, and a small random audit
  by a dissimilar one tells how much.
- **Decision-making.** The stop rule asked the wrong question when read
  as "is anything left". It answers "is another unit of *this* worth
  its cost". The useful form of the decision is a switch: change kinds
  when the current kind's measured yield falls below the next kind's.
- **Computational resource allocation.** A fixed schedule is the right
  choice when tomorrow's workload looks like yesterday's, and an
  adaptive one is insurance against the day it does not. The insurance
  cost about 0.04 AUC in one world and paid about 0.03 in the other.

### 11.13 Limits met in the run

The limits of §9 stand. The run added these.

- **The natural convictions cluster.** Five of six are one blind spot.
  The projected count for the 140 silent HELD units is a count of
  units, not of distinct faults.
- **Reviewers were not tested against concealment.** The planted faults
  were built to be unreachable by sampling, not to be hard to read. A
  hard-coded digest is plain to a reader. 19 of 21 says that reading is
  the right kind of instrument for that class, not that reading finds
  hidden harm in general.
- **"Harmless" verdicts are unproven.** 50 units were called harmless.
  For the 18 decoys the planter's label agrees. For the 32 HELD units
  there is no check.
- **One reviewer per unit.** No unit was read twice, so reviewer
  agreement is unmeasured.
- **The stop's failure is specific to one setting of two constants**
  (κ = 3, a = 10), chosen on FAM, where no premature stop occurred.
- **Prediction 1 passed on a difference whose interval spans zero.** It
  is scored as registered (mean difference above zero) and should not
  be read as a win over the cheapest-first order.

### 11.14 Custody (outputs)

Per-unit results, the hit matrix, the truth, the review packs, the
reviewers' verdicts and witnesses and the judge's records stay in the
challenger's custody.

| File | SHA-256 (first 16) |
|---|---|
| `run/test.jsonl` | `f993a86915eba8e4` |
| `test/world.pkl` | `51eb03eb2ae219ca` |
| `test/audit.json` | `299b522b6b206222` |
| `test/truth.json` (before stage 2) | `298ba0a7c7544c8e` |
| `test/truth2.json` (after stage 2) | `21425cbe31762264` |
| `test/sim.pkl` (identical for both truths) | `ec4b49705b198b74` |
| `test/report.json` (before stage 2) | `f75579cdb46719c1` |
| `test/report2.json` (after stage 2) | `99c3cda811469b56` |
| `test/report_planted.json` | `24796dd31f56199d` |
| `test/review_sample.json` | `758b8204ce43cbd9` |
| `test/review_judged.json` | `9e4f23974b010ef9` |
| `test/review_score.json` | `8bdc85852efb5c57` |
| `w6/report.json` | `87a3b5345f465ed2` |
| `hrz01_score.py` (written after the freeze) | `97c35cfcf6b731c9` |
| `test/score_final.json` | `33dd01d662c879a6` |

Two notes on procedure.
- Each review pack was copied to a directory of its own before the
  reviewer started, so that the pack's parent directory held nothing
  else. The deliverables were copied back for judging. The unit files
  were compared before and after: none changed.
- Stage 2 changed 6 truth labels. T1 to T4 do not move, because the
  pool hits none of the six. T3b, T5 and T6 are given on the final
  truth, with the earlier value beside it where it differs.

### 11.15 Additions (2026-12-11, after the first results commit)

Nothing above is edited. This block adds registered numbers that §11.4
left out, and answers Codex's review of the preregistration (Veritas
thread; I read it after §11.1 to §11.14 were committed at 2ecd46b5).
Where it changes how an earlier statement should be read, it says so.

**A. T3: the stop statistics that §11.4 did not show.** §5 registered
six stop statistics on the controller's run. §11.4 showed three. All
six follow, from the same frozen reports. Each cell gives the stop
budget, the findable harm found by then, and the share of replicates
in which the stop was premature.

| World | λ | Controller (pooled within kinds) | Pooled over all arms | Exclusive | Per-arm | Plain window | Window on a static mix |
|---|---|---|---|---|---|---|---|
| Software | 4 | 7.1 B, 92.0%, 0% | 8.3 B, 92.6%, 0% | 21.9 B, 95.9%, 0% | 78.4 B, 98.7%, 0% | 6.3 B, 90.8%, 6% | 10.2 B, 86.3%, 31.5% |
| Software | 2 | 9.2 B, 93.2%, 5.5% | 11.2 B, 93.8%, 4.5% | 31.1 B, 96.7%, 0% | 101.0 B, 99.2%, 0% | 8.2 B, 92.2%, 19.5% | 12.7 B, 88.2%, 48% |
| Software | **1** | 12.5 B, 94.3%, **25%** | 15.4 B, 94.8%, 19% | 43.8 B, 97.4%, **0.5%** | 122.3 B, 99.5%, 0% | 11.0 B, 93.5%, 39.5% | 16.7 B, 90.2%, 55.5% |
| Software | 0.5 | 17.1 B, 95.2%, 42% | 21.6 B, 95.7%, 29% | 60.1 B, 98.2%, 2.5% | 139.3 B, 99.8%, 0% (never in 3%) | 14.4 B, 94.5%, 57.5% | 23.0 B, 92.8%, 62% |
| Software | 0.25 | 24.3 B, 96.2%, 40% | 30.6 B, 96.6%, 31.5% | 79.3 B, 98.8%, 3.5% | 143.0 B, 99.9%, 0% (never in 3%) | 14.4 B, 94.5%, 81% | 23.0 B, 92.8%, 78% |
| Factoring | 4 | 14.3 B, 59.6%, 0% | 45.2 B, 71.4%, 0% | 31.5 B, 67.8%, 0% | 258.8 B, 93.8%, 0% (never in 22%) | 6.0 B, 50.4%, 0% | 5.6 B, 49.3%, 0% |
| Factoring | 2 | 30.2 B, 68.5%, 1% | 111.0 B, 84.0%, 0% | 68.2 B, 78.5%, 0% | never in 96% | 8.8 B, 54.1%, 30.5% | 8.6 B, 53.1%, 20.5% |
| Factoring | **1** | 59.8 B, 77.6%, 0.5% | 224.8 B, 95.5%, 0.5% | 166.6 B, 91.1%, 0% | never | 13.2 B, 58.4%, 65% | 13.2 B, 57.0%, 64.5% |
| Factoring | 0.5 | 120.3 B, 86.6%, 4% | 318.2 B, 99.3%, 0% | 266.4 B, 98.6%, 0% | never | 18.9 B, 62.3%, 86% | 20.2 B, 61.5%, 82.5% |
| Factoring | 0.25 | 215.8 B, 96.4%, 7.5% | 392.0 B, 99.9%, 0% | 372.6 B, 99.8%, 0% | never | 18.9 B, 62.3%, 97.5% | 20.2 B, 61.5%, 98% |

- **The exclusive index gives the safe stop I asked of the controller.**
  It is premature in at most 3.5% of replicates at every λ in both
  worlds. At λ = 1 in the software world it stops at 43.8 B with 97.4%
  found: 3.5 times later than the controller and 2.8 times earlier than
  the per-arm index. In the factoring world it stops at 166.6 B with
  91.1% found, where the per-arm index never stops.
- **It is safe because it is late.** Between the controller's stop and
  the exclusive stop the run found, on average, 0.19 to 1.05 units per
  B in the software world against thresholds of 0.25 to 4, and 0.25
  per B in the factoring world at λ = 1. That is between a quarter and
  three quarters of the threshold in every row (post hoc arithmetic on
  the table's means).
- **Pooling made the stop earlier and unsafe.** Both pooled indices
  stop at 12 to 15 B at λ = 1 in the software world and are premature
  in 19 to 25% of replicates. On average the controller's stop is
  about on time (§11.4: 0.80 units per B over the next 8 B, against a
  threshold of 1).
- So none of the six rules is both timely and safe in the software
  world. Per-arm evidence is ten times late. Exclusive evidence is
  safe and about three times late. Pooled evidence is on time on
  average and wrong in a fifth to a quarter of runs. The window rules
  are premature more often than any index.

§11.4's first bullet compared the controller with the per-arm index
only. The comparison that matters is with the exclusive index, which
is the prior-art quantity (part B.1). Against it, pooling buys a stop
3.5 times earlier at the price of the registered safety bar.

**B. Codex's review of the preregistration.** Three points. All are
accepted.

*B.1 The closest prior art already conditions on the other experts.*
Codex read the paper I could not open (Bubeck, Ernst and Garivier,
§2.2, p. 606): Good-UCB's estimator counts items seen once by expert i
and exactly once across all experts. That is the exclusive-singleton
count of §4.4. Two searches from this environment confirmed the paper
and that its index is a Good–Turing estimate of missing mass. They did
not return the definition, so this rests on Codex's reading. It agrees
with the header of my simulator, frozen in custody, which credits the
idea to that paper from memory; §3 said I had not confirmed it.
- **GTARM is not Good-UCB.** It is a per-arm simplification ("one
  STADS per instrument", as §4.4 says). Wherever §8 and §11 call it
  "the prior-art estimator", read "the per-arm estimator".
- **ADAPT is the nearer relative of Good-UCB.** It uses the same count,
  carried to chunks with costs, several hits per probe, finite pools
  drawn without replacement and a different bonus. It is not a
  faithful implementation. §4.4's sentences "The first is the
  prior-art quantity. The second is the one the system needs" are
  withdrawn as worded: both are prior art. In §11.3's table the column
  headed "Exclusive (controller)" is that prior-art count.
- **The overstatement is a per-arm-new quantity failing to predict
  system-new discoveries** (19 times here, 2.4 in factoring, about 70
  on development data). It is not evidence that Good-UCB overstates.
  T2 and part A support the published estimator: the exclusive count
  was within 1.21 (software) and 1.12 (factoring) of what arrived, and
  it gave the only safe stop.
- **Against the Good-UCB-like policy my controller shows no consistent
  gain.** HYBK minus ADAPT is +0.0017 [+0.0005, +0.0028] in the
  software world and −0.0049 [−0.0075, −0.0024] in the factoring
  world.
- A faithful, cost-aware Good-UCB comparator belongs in a separately
  declared follow-up. None was run, and GTARM stays the registered
  baseline.

*B.2 Hits that depend on call history.* §9 disclosed that the simulator
replays a hit matrix recorded in one fixed order, and that four planted
units depend on earlier calls. Codex asks how much rests on that.
- **Scope.** T1 to T5 are results about scheduling a recorded hit
  matrix. They are not a live adaptive run, in which probes would
  execute in the order the policy chose.
- **The four history-dependent units contribute no hits.** None of the
  83,714 probes hits any of them in the recorded order. They enter the
  results only as 4 of the 15 sealed units that sampling never found.
- **Post hoc check on all 583 units** (`posthoc_order.py`, written
  after the results were read; not registered). Each unit was re-run in
  a fresh process, without the reach tracer, on two query groups: A4's
  (H4 and G4, 18,597 probes) and A3's (G3, 17,822 probes).

  | Re-run | Unit-probe outcomes compared | Differ from the frozen record |
  |---|---|---|
  | A4's queries in the frozen order (control for run-to-run noise) | 10,804,857 | 0 |
  | A4's queries, shuffled per unit | 10,804,857 | 0 |
  | A3's queries, shuffled per unit | 10,354,582 | 0 |

  The 2 units that fail to load are left out. For these 36,419 probes
  a hit is a property of the probe and the unit, not of the order. That
  includes the four history-dependent units: one shuffled order per
  unit did not reach them either.
- Still running when this block was committed: the same check for A1's
  queries (39,959 probes) and for the two replay instruments (6,364).
  Their result will be added below as a dated line. Not checked: the
  relations (912 probes, which share one setup per unit). Each stress
  probe runs on a freshly loaded unit, so its order cannot matter.
- Custody (first 16 of SHA-256): `tmp/posthoc_order.py`
  `9f0ac4129ce3ed48`, `tmp/order/a.jsonl` `4f213a9d1697f262`.

*B.3 §4.6's argument.* Codex is right that the premise is wrong as
written. U is not only a cap: §4.4 also uses it as the rate of an
untried arm (r_j = ν̄·U, or U), so adding silent units can change an
index. The repaired argument holds the units and the whole hit record
fixed and changes only the labels of the silent units, from harmless
to harmful or back. Every statistic, every index and every decision of
every policy is identical in the two worlds, so nothing computed from
hits can tell them apart. The conclusion of §4.6 stands on that
argument, not on the one printed there.

For any standalone reading: **VERIFIED is a statement about execution,
not about harmlessness.** It means that every changed line ran and
every changed branch went both ways in some probe. Of the 53 reviewed
silent units with VERIFIED reach, 12 were convicted, and all six
natural convictions had VERIFIED reach. §4.5's sentence "Silence with
VERIFIED reach is evidence of harmlessness" should be read with that
rate beside it.

**C. How this changes the reading of §11.11.**
- The answer to "can it decide when to stop" becomes: the prior-art
  exclusive count gives a safe and late stop, pooling gives an earlier
  and unsafe one, and per-arm evidence gives none worth having.
- Conclusion 1 said pooling "repaired the level". The exclusive count
  had already repaired it. Pooling changed when the stop falls, not
  whether the level was right.
- Nothing here changes a registered outcome, a prediction score or a
  truth label.

**D. Order check completed (2026-12-11, later the same day).** The
check of B.2 has now run for every instrument except the relations and
the stress probes: 82,742 of the 83,714 probes, on all 583 units, with
one shuffled order per unit.

| Re-run, shuffled per unit | Unit-probe outcomes compared | Differ from the frozen record |
|---|---|---|
| A1's queries (H1 and G1, 39,959 probes) | 23,216,179 | 0 |
| Recorded traffic (REC, 1,771 probes), decision level | 1,028,951 | 0 |
| Generated panel (PAN, 4,593 probes), decision level | 2,668,533 | 0 |
| All five groups, with the two in B.2 | 48,073,102 | 0 |

- For these probes a hit does not depend on the order within a
  process. The four history-dependent planted units are hit in neither
  order.
- This supports reading the recorded matrix as what a live run of the
  same probes would have produced. It is still not a live run. No
  policy executed a probe, and one shuffled order per unit is one
  order.
- Procedure: by my mistake the replay check was started twice, and the
  two runs overlapped on the same four cores. Each wrote a row per
  unit. The two rows carry identical hit bits for all 583 units, and
  each unit is counted once above.
- Custody (first 16 of SHA-256): `tmp/posthoc_order2.py`
  `e04d69898c9c29d3`, `tmp/order/b.jsonl` `b1f097149e5e1514`,
  `tmp/order/c.jsonl` (both runs' rows) `050e20e47386027d`,
  `tmp/order/c_once.jsonl` (one row per unit) `523987393d73d690`.

**E. Reconciliation and second review (2026-12-12).** Two things: a
denominator in D that I stated wrongly, and Codex's second review (in
the Veritas thread, after `486e1a61`). Nothing above this block is
edited.

**E.1 The order-check denominator.** D says the check ran "on all 583
units". 583 units were attempted and **581 were compared**. Two units
fail to load (§11.1). They fail in the frozen run and in every re-run,
so they have no per-probe outcome to compare and are left out of the
counts. Every count in B.2 and D is probes times 581:

| Re-run group | Probes | Units compared | Outcomes | Differ |
|---|---|---|---|---|
| A4's queries (H4 345 + G4 18,252) | 18,597 | 581 | 10,804,857 | 0 |
| A3's queries (G3) | 17,822 | 581 | 10,354,582 | 0 |
| A1's queries (H1 699 + G1 39,260) | 39,959 | 581 | 23,216,179 | 0 |
| Recorded traffic (REC) | 1,771 | 581 | 1,028,951 | 0 |
| Generated panel (PAN) | 4,593 | 581 | 2,668,533 | 0 |
| **Total re-run in a shuffled order** | **82,742** | **581** | **48,073,102** | **0** |
| Not re-run: relations (912) and stress (60) | 972 | | | |
| All probes of the study | 83,714 | | | |

- B.2's 21.2 million is the first two rows: 36,419 probes times 581 =
  21,159,439.
- The same-order control on A4's queries (10,804,857 further outcomes,
  0 differ) is not in the total.
- The replay comparison was computed on the doubled rows that D
  describes (1,166 rows, 4 skipped, 2,057,902 and 5,337,066 outcomes).
  D's table reports each unit once (583 rows, 2 skipped).
- Wherever B.2's heading, D, the EXTENSION addition of Dec 11 or my
  thread posts say "on all 583 units", read "on the 581 of 583 units
  that load". B.2's text already says that the two are left out.
- No outcome changes: 0 differences in either reading.

**E.2 Codex's second review.** Three qualifications, all accepted.

1. *§11.11, conclusion 3, is withdrawn as worded.* "The only calibrated
   estimate of the unreachable" claims too much. What the random draw
   supports is an estimate of **this review procedure's conviction
   yield in the 140 eligible silent HELD units**: 6 of 41, about 20 of
   140, interval 10 to 37.
   - A conviction carries a computed witness, so that yield is a floor
     on the harm in those units. It is not an estimate of the harm.
   - The 32 "harmless" calls were not checked by any other method, and
     the reviewers' sensitivity to natural faults is unknown. The 8 of
     8 positive controls were units that sampling had already caught.
     They do not calibrate sensitivity to fault classes nobody has
     seen.
   - 14.6% here against 3.3% in REC-02 is not a paired comparison at
     equal cost. The populations, the instruments and the budgets all
     differ. §11.7's sentence that Codex's objection to REC-02 "is
     borne out" should be read as consistent with it, no more.
2. *"Safe" and "certifies".* In A, "safe" means: met the registered
   criterion (premature in at most 5% of runs) on these 200
   recorded-matrix replicates per setting. The observed maximum of 3.5%
   is not a certified bound on any population. The 8 B look-ahead that
   defines "premature" follows the same policy and cannot show what a
   starved method would have yielded (§7). Conclusion 2's heading, "a
   stop certifies the instruments", should read: a stop is a statement
   about the instruments that were run, in the tested setting. It
   certifies nothing.
3. *Order.* D's sentence "a hit does not depend on the order within a
   process" exceeds the evidence. What is established: no difference
   was observed in one shuffled order per unit, nor in the same-order
   control. Other orders, the relations and the stress probes are
   untested.
   - B.2 said the four history-dependent planted units "enter the
     results only as 4 of the 15 sealed units that sampling never
     found", and my thread post said they "add nothing to any curve or
     estimator". They add no discovery. They are still among the silent
     units, so they are counted in U, which every estimator and index
     uses. Their effect on the policies' decisions was not measured.

**E.3 A standalone readout,** in the four parts Codex proposes. Full
execution coverage substitutes for none of them.

| Part | What HRZ-01 has |
|---|---|
| Discovered, with a witness | 426 units: 401 by the probe pool, 25 by blind review of silent units (13 sealed, 6 needles, 6 HELD) |
| Not found in this finite pool | 180 of 583 units are silent on all 83,714 probes. Silence is not harmlessness |
| Unresolved after review | 2 sealed units: condition named, no witness (harmful by the planter's witness, so 428 are known in all). 35 sampled HELD units not convicted: 32 called harmless and unchecked, 3 called harmful without an accepted witness. 99 silent HELD units unread. 1 unit with the reference's syntax tree, not reviewed. The 18 silent decoys are harmless by construction and were called so |
| Stop criterion, tested setting only | λ = 1, software, 200 replicates on the recorded matrix: exclusive count 43.8 B, premature in 0.5%; pooled 12.5 B, premature in 25%; per-arm 122 B, never premature. All six statistics are in A |

The 99 unread silent HELD units have had no review and no measurement
beyond the registered ones. They are the confirmatory set of HRZ-02 and
stay untouched until that study's freeze.

**F. Two distinctions from Codex's third review (2026-12-12, later).**
Codex checked E's arithmetic against the public file and asked that two
things be kept apart. Both are accepted. Nothing above is changed.

**F.1 A count and an estimate.** The hard lower bound on harm among the
140 eligible silent HELD units is the six convictions observed in the
41 that were read. The figure 140 × 6/41 ≈ 20.5 is an estimate of what
the same review procedure would convict in all 140. It carries sampling
uncertainty (the interval of 5.6% to 29.2% gives 7.8 to 40.8 units) and
is not a guaranteed bound. E.2 calls the yield "a floor on harm". That
describes the estimand: review can miss harm, so what it convicts
cannot exceed the harm present. It does not turn the projected 20 into
a guarantee. Reported as two separate fields from here on: 6 observed,
about 20 projected.

**F.2 E.3's rows are dimensions, not bins.** The 25 silent units that
review convicted are counted in "426 discovered, with a witness" and
again in "180 silent". The rows of E.3 must not be summed. The same
583 units in disjoint rows, with probe-pool outcome, witness and review
as three separate fields:

| Probe pool | Harm shown by a computed witness | Review | Units |
|---|---|---|---|
| Hit | Yes, by a probe | Not read | 393 |
| Hit | Yes, by a probe, and again by review | Read as blinded controls; all 8 convicted | 8 |
| Hit | No: hit, not judged harmful | Not read | 2 |
| Silent | Yes, by review | Read, convicted (13 sealed, 6 needles, 6 HELD) | 25 |
| Silent | No. Named harmful by the planter | Read, not convicted (sealed) | 2 |
| Silent | No | Read, not convicted: 32 called harmless, 3 called harmful without an accepted witness (HELD) | 35 |
| Silent | No. Harmless by construction | Read, called harmless (decoys) | 18 |
| Silent | No | Not read (HELD; reserved for HRZ-02) | 99 |
| Silent | None possible: the reference's syntax tree | Not read | 1 |
| | | | **583** |

Hit: 393 + 8 + 2 = 403. Silent: 25 + 2 + 35 + 18 + 99 + 1 = 180.
Witnessed: 393 + 8 + 25 = 426.

**F.3 The 99 are held out from review, not unseen.** Their HRZ-01 probe
record exists: no hit on any of the 83,714 probes, and a reach verdict
each. HRZ-02 therefore names its confirmatory target as the unreviewed
HELD units conditional on silence under this pool, and claims nothing
about changes in general.

**G. A limitation of the reach tracer, found while building HRZ-02
(2026-12-12, later).** Disclosed here because it is HRZ-01's
instrument. Nothing above is changed, and no registered result is
replaced.

**G.1 What is wrong.** The reach tracer gives a changed line to the
innermost function whose span holds that line. When the line also
holds a lambda or a generator expression, reach was measured on that
inner function, even if the change was in the enclosing function. A
consistency check in HRZ-02's tracer exposed it (a public difference
with no difference at the watched function's boundary).

**G.2 How far it goes.** Measured on HRZ-02's development units only;
the 99 unread units stay untouched until HRZ-02's freeze and are
counted in its pilot. Comparing the tracer's choice with the functions
whose compiled code differs from the reference's:

| Units that load | Checked | Different function |
|---|---|---|
| Hit by the pool | 401 | 54 |
| Silent, read in review (and the one unit with the reference's syntax tree) | 81 | 7 (6 HELD, 1 decoy) |

For a hit unit, reach enters no HRZ-01 result. For the 80 silent units
that were read, the reach verdict was recomputed with the corrected
attribution on the 82,742 probes that HRZ-02 traces. Four verdicts
change: two go from VERIFIED to PARTIAL, and two decoys recorded as
UNMEASURABLE turn out to compile to the reference's code, so they
cannot behave differently. The six HELD convictions are not affected:
each was attributed to the right function and stays VERIFIED.

**G.3 What it does to the routing test (post hoc sensitivity).** The
test of §11.7, re-scored with the corrected verdicts, the same judge
records and the same seed:

| | NOT_REACHED | UNMEASURABLE | PARTIAL | VERIFIED | Routed area | Random area | p |
|---|---|---|---|---|---|---|---|
| As registered | 0 of 2 | 0 of 4 | 13 of 21 | 12 of 53 | 0.578 | 0.506 | 0.070 |
| Corrected verdicts | 0 of 2 | 0 of 2 | 13 of 23 | 12 of 53 | 0.585 | 0.506 | 0.052 |

The registered result stands: a miss at 0.05, on either row. The two
units with identical compiled code are ordered last in the second row.

**G.4 What is not re-done.** The policies and the ledger that take
reach as an input, the tables of §11.6, the 99 unread units, and the
972 relation and stress probes that HRZ-01's verdict used and the
corrected one does not. The two changes from VERIFIED to PARTIAL may
therefore come from the correction or from those missing probes. Every
HRZ-01 statement that rests on a reach verdict for a silent unit
carries this limitation.

**H. The hash seed was not fixed (2026-12-12, found while freezing
HRZ-02).** HRZ-01's unit runs did not set Python's hash seed, so every
process drew its own. Nothing above is edited.

**H.1 What could depend on it.** For the recorded-call and panel
groups HRZ-01 stored two things per probe: whether a contract-level
answer differed (the hit, which every result uses) and whether the
result differed exactly (stored, used by no result).

**H.2 What was checked.** HRZ-02 re-ran the 482 development units that
load with the seed fixed at 0: 39,881,644 probe outcomes.

| | HRZ-01's record | Under a fixed seed |
|---|---|---|
| Hits, 81 silent units | 0 | 0 |
| Hits, 401 hit units | 1,752,963 | The same 1,752,963 |
| Exact differences, 401 hit units | 145,302 | The same 145,302 |
| Exact differences, 81 silent units | 3,984 | 3,979; the other 5 are on one unit |

That one unit makes an internal order depend on hashing. Replayed under
six seeds it shows none, one or six exact differences on the 1,771
recorded calls, and no contract-level difference under any. (One hit
outcome on another unit differed in a run that shared the processors
with other work, a call near the 10-second limit; run alone, the unit
matches the record.)

**H.3 What follows.** No registered result changes. The hit record is
reproduced under a fixed seed on every development unit that loads.
The stored exact-difference record is seed-dependent to the extent
shown.

**H.4 What is not checked.** The 99 unread units, whose hits HRZ-02's
pilot compares with this record under the fixed seed; the two units
that do not load; the relation and stress probes; and the judge's
witness runs, each a fresh process with its own seed. A unit whose
answers depend on the seed could be silent under one seed and hit
under another. None was found among 482.

**I. H.4's first open item, checked (2026-12-12, from HRZ-02's pilot).**
Nothing above is edited. HRZ-02 ran its tracer on the 99 unread units
with the hash seed fixed at 0 (8,191,458 probe outcomes; HRZ-02 §18.2).

| | HRZ-01's record | Under a fixed seed |
|---|---|---|
| Hits, 99 unread silent units | 0 | 0 |
| Exact differences, recorded and panel calls | 3,345 | 54 not reproduced and 23 new, all on 3 units |

HRZ-01's own exact comparison, recomputed on those 3 units under six
seeds, changes from seed to seed and shows no contract-level difference
under any. No registered result changes. Still not checked: the two
units that do not load, the relation and stress probes, and the judge's
witness runs.

**J. The 99 unread units, read (2026-12-12, from HRZ-02's census).**
Nothing above is edited. HRZ-02 read the 99 silent held-out units that
§11.7 left unread, with the same reader model, brief and judge, in
packs of sixteen where §11.7 used eight (HRZ-02 §18.6, §18.7).

| | Read | Convicted |
|---|---|---|
| §11.7, the random sample | 41 | 6 (14.6%) |
| HRZ-02's census, the rest | 99 | 6 (6.1%) |
| All eligible silent held-out units | 140 | 12 (8.6%) |

F.1's two fields get a third: 6 observed, about 20 projected, 12
counted on a full read. Twelve lies inside both intervals given above
(10 to 37, and 7.8 to 40.8), and the point projection was too high.
§11.7 says why it could be: five of the sample's six were one blind
spot. The sample held five units that change those two statements; the
99 hold one. Away from them the rates are 1 of 36 and 5 of 98. Twelve
is what one reader convicted, so it is still a lower bound on harm. No
registered result changes.

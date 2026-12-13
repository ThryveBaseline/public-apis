# HRZ-02: when is passing not enough?

**Preregistered 2026-12-12** by Fable / Challenger, before any outcome
below existed. This is an EXT-MR study, separate from VER-01 (see
`EXTENSION.md`). It changes nothing in VER-01's protocol, instruments,
hidden sets or gates, and nothing in HRZ-01, which stays exactly as
registered.

This file registers the complete design. Only two parts of it run under
this registration without a further decision: a zero-token stage on
development units (§8) and a pilot of 150,000 to 250,000 tokens (§9).
The full experiment (§10) is designed and frozen here and runs only if
the owner decides so after seeing the pilot.

## 1. Question

Mechanical verification passes a change when no check fails. HRZ-01
showed what that is worth at the limit: 83,714 probes from ten
instruments left 180 of 583 changed programs silent, and blind readers
who had to prove their findings then convicted 25 of the 80 silent
units they read.

Reading everything works, and it is expensive: 12,400 tokens per unit.
HRZ-02 asks whether a system can tell which passes to distrust.

- **Q1.** Can it identify, from evidence it already has or can get
  cheaply, when mechanical verification is insufficient, and escalate
  those cases to independent reasoning?
- **Q2.** Does escalating that way find a comparable number of
  consequential defects to reading everything blind, for substantially
  fewer resources?

The aim is a capability someone could use: a rule that turns "all
checks passed" into one of two statements, "passed, and here is why
that means something" or "passed, and here is why it may not", with a
measured error rate for each. If a simpler existing method does this as
well, that is the finding, and §6 names the simpler methods in advance.

| Stage | What | Tokens | Runs |
|---|---|---|---|
| 0 | The gate against known truth, on development units (§8) | 0 | Under this registration |
| Pilot | Tiers of the confirmatory units, counts only; three readers on six calibration units (§9) | 150,000 to 250,000 | Under this registration |
| Module 1 | The gate against reading everything, on the confirmatory units (§10.1) | About 1.29M, or 0.7M to 0.8M in the reduced design | Only on the owner's decision after the pilot |
| Module 2 | Are two readers independent? (§11) | About 0.65M | Only on the owner's decision |
| Module 3 | Does mechanical evidence help the reader? (§10.4) | About 0.4M | Only on the owner's decision |

## 2. What HRZ-01 left open

1. **Reading was not routed.** HRZ-01 ordered silent units by whether
   the pool had executed the change. That order found the planted
   faults and not the natural ones (routing test p = 0.070, a
   registered miss).
2. **All six natural convictions had executed changes.** Every changed
   line ran and every changed branch went both ways, and the probes
   still decided nothing. Coverage was complete and insufficient.
3. **Five of the six sit at one blind spot** of the pool (two
   statements of the witness search). Any routing rule fitted to them
   may have learned one place and not a principle.
4. **99 silent held-out units were never read.** HRZ-01 §11.15 E
   reserved them. They are this study's confirmatory set.
5. **One reader model did all the reading.** Nothing is known about
   whether a second reader would miss the same units.

## 3. Prior art, and what is not claimed

Checked by search on 2026-12-12 unless marked. Nothing here was found
by reading the papers in full; abstracts and summaries only.

**The signal is old.** A test can execute a fault and change the
program's state without the difference reaching anything a check reads.

- W. Howden, "Weak mutation testing and completeness of test sets",
  *IEEE TSE* SE-8, 1982, 371–379: judge a mutant by the state right
  after the mutated component, not by the output.
- Firm mutation (Woodward and Halewood, 1988; authors from memory):
  compare state at a chosen later point.
- The reachability, infection, propagation and revealability model
  (Ammann and Offutt's textbook; the RIPR form is from memory).
- D. Schuler and A. Zeller, "Covering and uncovering equivalent
  mutants", *STVR*, 2013 (first at ICST 2010): mutants that change
  coverage or return values elsewhere are much more often
  non-equivalent (reported precision 75%, recall 56%).
- K. Androutsopoulos, D. Clark, H. Dan, R. Hierons, M. Harman, "An
  analysis of the relationship between conditional entropy and failed
  error propagation in software testing", ICSE 2014; Clark, Hierons and
  Patel, 2019: squeeziness, an information-theoretic measure of how
  likely an infected state is to be masked.
- H. Du, V. Palepu, J. Jones, "Ripples of a mutation", ICSE 2024:
  infections often propagate far and still reveal no failure.
- R. Niedermayr, E. Juergens, S. Wagner, 2016; O. Vera-Pérez et al.,
  "A comprehensive study of pseudo-tested methods", *EMSE* 24, 2019;
  Descartes (ASE 2018): methods whose body can be removed without any
  test failing.

**Spending effort where the cheap check is weakest is old.**

- T. Chekam, M. Papadakis, M. Cordy, Y. Le Traon, "Killing stubborn
  mutants with symbolic execution", *TOSEM* 30(2), 2021: reasoning
  machinery aimed at the mutants that tests cannot kill.
- L. Chen, M. Zaharia, J. Zou, "FrugalGPT", 2023: a cascade that calls
  an expensive model only when a cheap one is not good enough.
- D. Madras, T. Pitassi, R. Zemel, "Predict responsibly", NeurIPS 2018,
  with the reject-option line before it (Chow 1970; Geifman and
  El-Yaniv 2017; Mozannar and Sontag 2020; these three from memory):
  learning when to defer to another decision-maker.
- R. Greenblatt, B. Shlegeris, K. Sachan, F. Roger, "AI control", ICML
  2024: a limited audit budget spent on the outputs a cheap monitor
  finds most suspicious.

**Models as judges of mutants is recent prior art.**

- Z. Tian et al., "Large language models for equivalent mutant
  detection", ISSTA 2024.
- Meta's ACH (FSE Companion 2025): an LLM equivalence detector with
  reported precision 0.79 and recall 0.47, or 0.95 and 0.96 after
  preprocessing.

**Reader independence cannot be assumed.**

- S. Goel et al., "Great models think alike and this undermines AI
  oversight", ICML 2025: model errors become more correlated as
  capability rises.
- A. Dawid and A. Skene, *JRSS-C* 28(1), 1979; S. Hui and S. Walter,
  *Biometrics* 36(1), 1980: estimating error rates of raters and tests
  with no gold standard. Both lean on conditional independence, which
  is the assumption in doubt here.
- Verification bias (Tenenbein 1970; Begg and Greenes 1983; both cited
  in HRZ-01): if only escalated cases are checked, the escalation
  rule's misses are invisible unless a random sample of the rest is
  checked too.

**Not claimed:** the infection signal, cascades, deferral, audit
sampling, or models reviewing code. **What may be new, and is the thing
under test:** using infection that the checks did not decide as the
trigger for independent, witness-backed review of real changes that
every mechanical instrument passed, measured against reading everything
and against simpler triggers, with the false-confidence rate of the
"nothing moved" verdict measured and not assumed. No exhaustive search
was made. "We did not find it" is the strongest statement available.

## 4. Units, and the wall between development and confirmation

All units are HRZ-01's 583: single changes to one reference program,
`agg1.py`. 523 are held-out natural changes from two sources (423 and
100). 60 were planted by a blind author: 25 needles, 15 sealed faults
built to escape sampling, 20 decoys built to look harmful and not be.
"Natural" means only that a change was not built to escape detection.
The 523 are small changes made by a mutation tool and by a blind
author. They are not defects collected from real projects.

| Set | Units | Use in HRZ-02 |
|---|---|---|
| **CONF** | The 99 held-out units that HRZ-01's pool left silent and that no reviewer has read (61 and 38 by source). Held out from review, not unseen: each has its HRZ-01 probe record (no hit, and a reach verdict) | Confirmatory only. Nothing of HRZ-02 is computed on them before this file is frozen. After the freeze the pilot computes their tiers and looks only at counts (§9). They are read only in the full experiment (§10) |
| DEV, silent and read | 41 silent held-out units read in HRZ-01 (6 convicted, 3 called harmful without a working witness, 32 called harmless) and 40 silent planted units | The gate was shaped on these (§5.3). They are spent |
| DEV, hit | 383 held-out units that some probe hit (381 judged harmful) and 20 planted units that were hit | Stage 0 (§8) and the pilot's calibration units (§9). Their tracer outcomes had not been analysed when this file was frozen (§12) |

The list of CONF ids is fixed: sha256 `38f4fbea…a786a9` (§14). Three
planted decoys compile to exactly the reference's code (one of them has
the reference's syntax tree, and HRZ-01 did not have it read). They
cannot behave differently. The gate puts them in tier 4, and they are
counted with the decoys in §5.3.

The confirmatory target is therefore the unreviewed held-out units,
conditional on silence under this pool (Codex's wording, Dec 12). The
41 units that were read were a simple random sample of the same 140,
so the 99 are exchangeable with them: the same two sources of changes
and the same pool. That makes the test fair, and narrow. It is not a
test on another program, another source of changes or another pool.

"Harmful" keeps HRZ-01's meaning. For a unit that a probe hit: the
unit's contract-level answer is wrong and the reference's is right,
judged against a blind author's independent implementation. For a
silent unit: a reviewer's witness, re-run by the judge in a fresh
process, on which the reference agrees with that implementation and the
unit does not (a conviction). A silent unit that nobody convicts is
**not shown harmful**. It is never called harmless.

## 5. The gate

### 5.1 What is measured

A tracer (`hrz02_core.py`) re-runs the 82,742 of HRZ-01's 83,714
probes that are single calls with an input (the 912 relation probes and
60 stress probes are not traced) on the unit and compares it, probe by
probe, with a table recorded once from the reference. It watches the
functions whose compiled code differs from the reference's. For each
probe:

| Signal | Meaning | Lineage |
|---|---|---|
| reach | A changed line ran, in a function that changed | Coverage; HRZ-01's tracer with one correction (§12.3) |
| state | The changed function ended with local values that differ from those of the reference's function of the same name | Weak mutation |
| boundary | The changed function returned, yielded or raised something different | Firm mutation |
| surface | A public function's result differed under exact comparison | Differential testing |
| hit | A contract-level answer differed. This is HRZ-01's frozen criterion; the tracer reproduces it as a check | |

Per unit there is also the reach verdict in HRZ-01's sense (did every
changed line run, and every changed branch go both ways), recomputed
from this run, and one whole-run signal: whether the module's shared
state differs after a probe group.

Cost: about half a CPU-minute per unit for all 82,742 probes. No tokens.

### 5.2 The rule

Evidence comes only from probes on which no contract-level answer
differed. A unit gets the first tier that applies.

| Tier | Name | Condition | Reading |
|---|---|---|---|
| 1 | STATE | Some probe left the changed function with different local values, or shared state differs after a group | The change did something, and nothing decided whether it mattered |
| 2 | UNTESTED | A changed line or one direction of a changed branch never ran, or the change cannot be measured (module level, a function the reference lacks, exit state not comparable) | The pool did not exercise the change |
| 3 | SURFACE | The changed function returned or raised something different, or a public result differed exactly, with no state difference at its exit | A difference was seen and judged not to change an answer |
| 4 | INERT | The change ran completely and nothing was seen to differ. Also any unit whose compiled code equals the reference's | The pool exercised the change and saw no effect |

Operating points: **NARROW** escalates tier 1. **WIDE** escalates tiers
1 and 2. **BROAD** escalates everything but INERT. Within a tier the
order is random.

### 5.3 Where the rule comes from, and how much to trust it

Two things were fixed in different ways.

**Fixed before looking at any tracer output:** the classes "not
exercised or not measurable", "exercised, some difference", "exercised,
no difference", and the rule that only the third is not escalated. That
is BROAD, and it is the textbook reading of the RIPR model.

**Fixed after looking at 81 development units:** putting STATE first
and splitting SURFACE from it. This is post hoc. It rests on the table
below, where five of the six convictions are one blind spot.

| Development units (silent, read in HRZ-01) | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Held-out, convicted (6) | 6 | 0 | 0 | 0 |
| Held-out, not convicted (35) | 5 | 9 | 11 | 10 |
| Planted, harmful (21: 15 sealed, 6 needles) | 6 | 11 | 0 | 4 |
| Planted, decoy (19) | 7 | 1 | 1 | 10 |
| All (81) | 24 | 21 | 12 | 24 |

Six of the 24 units in tier 1 are there only because shared state
differs after a group, with no difference in local values: one held-out
unit that was not convicted, three sealed faults and two decoys.

Read plainly:

- On held-out units the narrow gate holds 6 of 6 convictions in 11 of
  41 units. This is the result the rule was fitted to.
- **On planted units the narrow gate does not work.** It holds 6 of 21
  harmful units and 7 of 19 decoys. Decoys were built to look harmful
  and not be, and many of them change internal state. Needles and
  sealed faults were built to wait for an input the pool does not have.
- **INERT is not safe against a deliberate fault.** 4 of the 14 planted
  units in tier 4 are harmful (4 of the 11 whose code differs from the
  reference's). Complete execution with no observed difference is what
  a boundary fault looks like until the boundary value arrives.
- The wide gate holds 17 of 21 planted harmful units, and 8 of 19
  decoys. Most sealed faults are simply unexecuted, which HRZ-01
  already knew.

So the gate enters the test with one supporting population, one
population on which it already fails, and a known weakness at tier 4.
The confirmatory units are held-out, natural changes. Nothing here
predicts how the gate does against an adversary, except badly.

## 6. Simpler alternatives

Every alternative is a review order computed from the same run at no
token cost, frozen in `hrz02_analyze.py` before the outcomes exist.

| Order | Reads first | Why it is a fair rival |
|---|---|---|
| random | Nothing in particular | The floor |
| size | The largest change | The cheapest heuristic there is |
| reach | Changes the pool did not fully execute | HRZ-01's registered routing rule; coverage |
| exact | Units with an exact public difference | Plain differential testing, no tracer needed |
| infection | Units whose changed function returned something different | Firm mutation, one signal |
| broad | Everything but INERT | The a-priori rule of §5.3, with no post hoc ordering |
| site | Units that change a function where HRZ-01's review convicted a held-out unit | Defect history. With five of six convictions in one place, this may be all the gate has learned |
| survival | Units whose changed function has the highest share of development units that no probe hit | The "stubborn region" prior of mutation testing. Used on CONF only; in stage 0 it would be computed from the outcomes it is scored on |

Two alternatives cost tokens and are in the design as arms: reading
everything (§10), and a smaller model as the reader (§11).

If one of these matches the gate, the simpler one is the result. §10.3
says what "matches" means before any number exists.

## 7. What is measured

| The owner's measure | In this study |
|---|---|
| Additional consequential defects discovered | Convictions: units for which a reviewer's witness, re-run by the judge, shows the reference right and the unit wrong at the contract level. Counted per arm, per tier and in total |
| False positives | "Harmful" verdicts whose witness the judge does not confirm; convictions of decoys (should be zero by construction, so this checks the judge) |
| False confidence | Of the gate: the conviction rate in tier 4, and the known-harmful share of tier 4 in stage 0. Of a reader: known-harmful units called "harmless" |
| Token consumption and execution time | Tokens as reported by the harness for each reviewer agent, the figure HRZ-01 used; wall-clock time per reviewer; CPU-seconds of the tracer. Orchestration by the challenger is not counted in any arm |
| Correlated versus independent failures | Known-harmful units missed by two readers, against the product of their miss rates; the same model twice against two different models (§11) |
| Against simpler conventional alternatives | §6, by area under the discovery curve and by convictions found at the gate's own sizes |
| Does escalation beat reading everything | Convictions and tokens at NARROW, WIDE, BROAD and read-everything; the registered criterion of §10.3 |

## 8. Stage 0: the gate against known truth (no tokens)

The confirmatory test has one weakness that cannot be designed away:
its yardstick is a reader. Stage 0 tests the gate where truth does not
depend on any reader, on development units whose tracer outcomes were
not analysed before the freeze.

**8.1 Thinned pools.** Pretend the pool were smaller. A held-out
development unit that the thin pool does not hit is "silent" for it.
Its truth comes from everything the thin pool lacks: the rest of the
83,714 probes and HRZ-01's review. The gate is computed from the thin
pool's probes only.

| Thin pool | Probes | Stands for |
|---|---|---|
| **T1** (primary) | The recorded test-suite calls: 1,771 | A project that has only its own tests |
| T2 | T1 and the generated panel: 6,364 | Tests plus a fuzzer |
| T3 | T2 and the hand-written truth queries | Plus a reviewer's examples |
| T4 | A random 2% of all probes | A small sample of everything |
| T5 | One blind author's generated queries | One independent generator |

Positives are units known to be harmful (hit elsewhere and judged
harmful, or convicted in review). Negatives are units not shown
harmful. The two units that were hit and not judged harmful are left
out. A reviewed silent unit carries weight 140/41, because the 41
were a random sample of 140 and the other 99 are reserved.

Only the positives are new. Under every thin pool the negatives are
the 35 read units that were not convicted, which are among the units
the tier order was shaped on (with the whole pool, not a thin one), and
the six convicted units are among the positives. Stage 0 therefore
asks one thing cleanly: do harmful changes that a thin pool misses show
the signals the gate looks for? Under T1 every order is also scored
with the six convicted units left out.

**8.2 Near misses.** The held-out units that are harmful and were hit
by at most 10 of the 83,714 probes. Remove each unit's own hitting
probes and compute its tier: this is what the gate would have said had
the pool been a few probes poorer. They are compared with the 35 read
silent units that were not convicted.

**8.3 Registered tests.**

- **Z1.** Under T1 the tier order separates known-harmful from
  not-shown-harmful units: area under the curve above 0.5, with the
  lower end of a 95% bootstrap interval above 0.5.
- **Z2.** Under T1 the tier order beats the best alternative of §6
  (the one with the highest area): the interval of the difference lies
  above zero. If it does not and the alternative's area is higher, a
  simpler order wins. Otherwise the two tie, and a tie goes to the
  simpler order.
- **Z3.** Under T1 the weighted known-harmful share of tier 4 is at
  most 10%.
- **Z4.** Of the near misses, at least half are in tier 1 (Z4a), and at
  most 10% are in tier 4 (Z4b).

T2 to T5 are reported in full and are secondary. Label noise is
one-sided: some negatives are harmful and unknown, which pulls every
order's area toward 0.5.

## 9. The pilot (150,000 to 250,000 tokens)

The pilot answers three questions cheaply and on development units
only: does the yardstick work on natural harm, what does a read cost,
and do a second model or a mechanical report change anything. It spends
no token on any confirmatory unit.

**9.1 Steps.**

- **P0, no tokens.** Run the frozen tracer on the 99 CONF units. Look
  only at the count of units per tier, the count per reach verdict, the
  number of reach verdicts that differ from HRZ-01's record, and the
  consistency checks. No reviewer exists for these units yet, so no
  outcome can be seen.
- **P1, tokens.** A calibration pack K of six units, drawn by a fixed
  seed: five natural harmful units that the pool hit at most 10 times
  in 83,714 and that no reviewer has read (K+), and one decoy (K0).
  Their truth is known and does not depend on a reader. Three readers
  get the same pack in separate copies:

| Arm | Reader | Sees |
|---|---|---|
| A | M1, the model HRZ-01's reviewers ran on | HRZ-01's blind brief, word for word |
| B | M2, a smaller model from the same vendor | The same |
| C | M1 | The blind brief plus one mechanical report per unit: the tracer's counts and up to three example calls on which the changed function's state differed. For a K+ unit the report leaves out the probes that hit it |

  A and B start together. C is expected to cost what A cost, so it
  starts only if twice A's tokens plus B's tokens is at most 250,000.
  That keeps the pilot inside its budget whatever a read turns out to
  cost. Every "harmful" verdict is judged by HRZ-01's conviction rule,
  unchanged.

**9.2 Criteria, fixed now.**

| | Passes if | What a failure means |
|---|---|---|
| **G0** discrimination | Z1 holds, or the share of near misses in tier 1 is at least twice the share among the read units that were not convicted (5 of 35, so at least 2 in 7 near misses) | The gate shows no signal against known truth. No gate test is recommended |
| **G1** room to save | Tier 1 holds between 8% and 50% of the CONF units | Below: too few to test. Above: NARROW cannot halve the cost |
| **G2** the yardstick works | Reader A convicts at least 3 of the 5 K+ units | A census by this reader would measure the reader, not the gate |
| **G3** instruments sound | On CONF: no traced hit on a silent unit and no impossible signal pattern (handling below). In the pilot: no decoy convicted | Stop, fix, report |
| **G4** affordable | The census of §10 projects to at most 1.5M tokens at A's measured tokens per unit | Recommend the reduced design |

G3, handling of a hit on a CONF unit: the unit is run again alone. If
the hit does not recur it was a timing artifact (§12.3) and the second
run stands. If it recurs, the unit is hit under a fixed hash seed and
was silent in HRZ-01 only by its seed: it is reported and leaves CONF.
G3 fails if more than five units leave this way, or if any anomaly
stays unexplained.

G2 is weak by construction, and it is better to say so now: a reader
whose true sensitivity on such units is 0.9 passes with probability
0.99, one at 0.6 passes with 0.68, one at 0.3 with 0.16.

**9.3 What follows.** The pilot ends with a report to the owner: the
evidence, the criteria, and one recommendation among: run the census;
run the reduced design; run neither and say what the evidence supports
instead. All five criteria passing gives the first, G4 alone failing
the second, G0 or G2 failing the third. A G1 failure is reported with
whichever operating point still has room. Two module rules are fixed
too: the diversity module (§11) uses M2 only if arm B convicts at least
2 of 5, and the guided module is recommended only if arm C convicts
more K+ units than A, or as many with at most 85% of A's tokens.
**Nothing in §10 or §11 runs without the owner's decision.**

## 10. The full experiment (designed here, not yet authorized)

### 10.1 Module 1: the gate against reading everything

Reader M1 reads all 99 CONF units blind, with HRZ-01's brief, in packs
of eight. Five blinded controls from the development units are mixed in
(three known-harmful near misses, two decoys). Order and packs are
random and do not depend on the tiers. Readers never see tiers,
reports, ids or sets. The judge re-runs every witness.

This one arm is both things the question needs. It is "reading
everything", and each gate's result is the part of it that falls in the
escalated tiers. A gate's token cost is its number of units times the
measured tokens per unit. HRZ-01's rate projects the census to about
1.29M tokens in 13 packs.

**Reduced design**, if the owner prefers or G4 fails: every tier-1 unit
and a simple random sample of 30 of the others, with the same controls,
about 0.7M to 0.8M tokens depending on the size of tier 1. Units in the
sample stand for the rest of their stratum. It still tests H1 and
estimates the gate's recall, with wider intervals, and it cannot settle
H2.

### 10.2 Hypotheses

- **H1, enrichment.** The conviction rate in tier 1 is higher than in
  tiers 2 to 4 (one-sided Fisher exact test, α = 0.05).
- **H2, against simpler triggers.** The tier order has the largest area
  under the discovery curve of all orders in §6, and beats the best
  alternative with a 95% bootstrap interval above zero.
- **H3, false confidence.** The conviction rate in tier 4, with an
  exact interval. Registered expectation: at most 5%.
- **H4, controls.** The readers convict at least two of the three
  known-harmful controls and no decoy.

### 10.3 The criterion for Q2

Escalation is **comparable and substantially cheaper** if an operating
point named in §5.2 holds at least 90% of the convictions that reading
everything finds, in at most 50% of the units. NARROW and WIDE are both
checked and both reported. The complete curve is reported whatever
happens.

With fewer than five convictions among the 99 units, the gate is not
judged: the answer is "too few defects to tell".

An order of §6 reaches the Q2 criterion if the first half of the units
in that order holds at least 90% of the convictions (ties broken at
random, in expectation). "A simpler method wins" means: an order of §6
reaches the criterion when the gate does not, or has a higher area than
the tier order. "A simpler method ties" means: the tier order's area is
at least as high and the bootstrap interval of the difference includes
zero. A tie goes to the simpler method. Either is reported in the first
paragraph of the results, not below them.

### 10.4 Module 3: does the evidence help the reader?

M1 re-reads the tier-1 CONF units and the controls with mechanical
reports (arm C's brief). Paired with Module 1's blind read of the same
units: convictions gained and lost (exact McNemar test), tokens per
unit, and "harmful" verdicts without a working witness. About 0.4M
tokens. Recommended only under the rule of §9.3.

## 11. Readers and model diversity

Custody limits which models may read these units. They are mutants of
the VER-01 reference, and the builder firewall forbids sending them to
Codex's lab or to models that run there. Inside the challenger's
custody, three reader models are available at no added spend, all from
one vendor: M1; M2, smaller; and M3, the model that wrote the
reference.

**Different models are not assumed to be independent readers.** The
control for that assumption is the same model twice. If two fresh
contexts of M1 disagree as often as M1 and M2 do, model diversity adds
nothing beyond re-sampling.

**Module 2 (about 0.65M tokens).** Sixteen new calibration units
(thirteen K+ and three decoys) in two packs, read by M1, by M1 again in
a fresh context, and by M2 (M3 if M2 fails the rule of §9.3); and one
more M1 read of the pilot's pack K (and an M3 read of it, if M3 stands
in). That gives 18 known-harmful natural units, each read twice by M1
and once by a second model.

- **D1.** Same model: the share missed by both M1 reads, against the
  product of their miss rates.
- **D2.** Two models: the same for M1 and the second model.
- **D3.** The excess of joint misses over the product is smaller for
  two models than for one model twice.
- **Union gain.** Known-harmful units that the second reader convicts
  and the first missed, per 100,000 tokens. This is what a second
  reader is worth in practice.

Eighteen units will show only large effects. If M1 misses 30%, two
independent reads share about 1.6 misses and two identical reads 5.4.
Anything subtler needs several times the budget, and the report will
say so and not interpret noise.

**Arm X: readers from other vendors. Not run. Gated.** The owner asked
whether Codex and the locally hosted open models could contribute. They
cannot read custody units. They could read a purpose-built public
benchmark: a different small program, with planted and natural changes
and a sealed key, that reveals nothing about VER-01. That would be a
separate registered study. It needs the gate owner's ruling that it
does not touch the firewall, the owner's word on which models and what
load on the shared hardware are authorized, and no new spend. The
challenger asks in the Veritas thread and builds nothing until then.

## 12. Development, controls and disclosures

**12.1 What had been looked at when this file was frozen.**

- HRZ-01's complete results, which are public.
- The tracer's output for the 81 silent development units that
  HRZ-01's reviewers read. The tier table of §5.3 is that output.
- Integrity checks on every traced development unit (12.2). They
  compare the tracer with HRZ-01's frozen record and with itself. They
  do not compute tiers.
- A rehearsal of the stage 0 code on the 41 read silent units alone
  (six convictions against 35), to see that it runs. Under every thin
  pool the tier order and the site order both ranked the six near the
  top (areas 0.81 to 0.96 and 0.97). That is what fitting looks like
  and it is evidence of nothing; no hit unit entered it.

**Not looked at:** any tier, signal count or review order for the 403
hit development units, which are stage 0's material and the source of
the pilot's calibration units, apart from the few items listed at the
end of 12.3; and anything on the 99 CONF units beyond
HRZ-01's record of them (no hit; reach verdicts, seen only inside
HRZ-01's aggregate tables). The tracer had not been run on them.

**12.2 Is the tracer right?**

- A self-test on a toy module with known answers passes.
- Negative controls: the reference run a second time (four probe
  groups), and the reference in its re-printed form (five groups),
  compared with the reference table. Differences in function tables,
  public results and shared state: 0.
- On the 81 silent development units, 6,702,102 probe outcomes: hits
  that differ from HRZ-01's frozen record, 0; public differences
  without a difference at the changed function's boundary, 0; boundary
  or state differences on a probe that ran no changed line, 0. On the
  two groups where HRZ-01 recorded exact differences, the tracer sees
  none that HRZ-01 did not, and does not see 5 of HRZ-01's 3,984. The
  five are on one unit and depend on Python's hash seed (§12.3).
- On the 401 hit development units that load (2 of 403 do not),
  33,179,542 probe outcomes: hits that differ from HRZ-01's frozen
  record, 0 of 1,752,963; hits without a public difference, 0; public
  differences without a boundary difference, 0; exact differences
  against HRZ-01's 145,302, none missing and none extra.
- Two complete runs of the hit units exist, before and after the
  attribution fix of 12.3. For the 349 units whose watched functions
  did not change, every signal on every probe is identical in both,
  with the one exception described under *Timing* below.
- One pattern looks impossible and is not: a boundary difference on a
  probe that ran no changed line. It happens when a change makes a line
  stop running (an `if` turned into `elif`). It is counted and shown,
  not treated as an error.

**12.3 What the checks found, all dealt with before any analysis.**

*Values.* The first comparison of values ignored the attributes of
exception objects. A causality check (a public difference needs a
difference at the changed function's boundary) exposed 570 probes on
one unit. The canonical form was extended to exceptions and to other
objects with state, the reference tables were rebuilt and every run
was repeated.

*Attribution.* The same check, on the hit units, exposed a second and
larger defect, inherited from HRZ-01's reach tracer. That tracer gives
a changed line to the innermost function whose span holds it. A line
that also holds a lambda or a generator expression was therefore
measured on that inner function, even when the change was in the
enclosing one. 61 of the 482 development units that load were affected
(7 of 81 silent, 54 of 401 hit). The six convicted held-out units were
not. HRZ-02's tracer now watches the functions whose compiled code
differs from the reference's, and measures reach on those. Every
development unit was run again; §5.3 and 12.2 are from that run.
HRZ-01's own record carries the limitation in a dated block (HRZ-01
§11.15 G), with its routing test re-scored as a sensitivity check.

*Timing.* In the second run of the hit units one probe outcome on one
unit differed from HRZ-01's record: a call that takes several seconds
ran into the 10-second limit while the challenger's own analysis
scripts competed for the processors. Run again alone, the unit matches
HRZ-01's record on every probe, and that run replaced the contested
row (the row as first written is kept). Rule from here on: the tracer
runs with nothing else on the machine, and any hit that differs from
HRZ-01's record is run again alone before it is believed.

*Hash seed.* HRZ-01 did not fix Python's hash seed; this study fixes it
at 0. One silent development unit makes an internal order depend on
hashing. Replayed under six seeds, its exact differences on the
recorded calls change (none, one, or six of 1,771) and its
contract-level answers never do. HRZ-01's results use contract-level
hits, which this study's fixed-seed runs reproduce on all 482
development units that load. HRZ-01's stored exact-difference record is
not used by its results, and is seed-dependent to this extent (HRZ-01
§11.15 H).

*What the challenger saw while finding these:* per-unit counts of the
failed check and the text of the changes for 20 hit units; in a smoke
test of the fix, the tier of five hit units computed with their
hitting probes included; for the timing artifact, the signal counts
of one hit unit, which is in the pool the calibration units are drawn
from; and totals, over all hit units, of signals that differ between
the two runs. None of these is a stage 0 outcome, which removes or
thins the hitting probes, and no table by label was computed.

**12.4 Prior exposure of readers.** No reviewer has read any K+ unit.
Decoys come from the 18 that HRZ-01's reviewers read. Each reviewer is
a fresh agent with no memory of any other.

**12.5 Changes after the freeze** are dated blocks at the end of this
file. Nothing above them is edited.

## 13. Predictions

Registered so that the forecast can be scored (Brier), as in HRZ-01.

| # | Statement | Probability |
|---|---|---|
| 1 | Z1: under T1 the tier order separates known-harmful from not-shown-harmful units | 0.75 |
| 2 | Z2: under T1 the tier order beats the best simpler order | 0.30 |
| 3 | Under T1 some simpler order has an area at least as high as the tier order's | 0.50 |
| 4 | Z3: under T1 tier 4's known-harmful share is at most 10% | 0.30 |
| 5 | Z4a: at least half of the near misses are in tier 1 | 0.45 |
| 6 | Z4b: at most 10% of the near misses are in tier 4 | 0.45 |
| 7 | G0 passes | 0.70 |
| 8 | Tier 1 holds between 15% and 40% of the CONF units | 0.65 |
| 9 | Arm A convicts at least 3 of the 5 K+ units | 0.70 |
| 10 | Arm B convicts fewer K+ units than arm A | 0.60 |
| 11 | Arm B convicts at least 2 of 5 | 0.55 |
| 12 | Arm C convicts at least as many K+ units as arm A | 0.65 |
| 13 | Arm C uses at most 85% of arm A's tokens | 0.35 |
| 14 | No arm calls the decoy harmful | 0.85 |
| 15 | Arm C runs: twice arm A's tokens plus arm B's is at most 250,000 | 0.60 |
| 16 | All of G0 to G4 pass | 0.35 |
| 17 | (full) Reading everything convicts between 8 and 22 of the 99 units | 0.70 |
| 18 | (full) H1: tier 1 is enriched | 0.55 |
| 19 | (full) NARROW meets the Q2 criterion | 0.30 |
| 20 | (full) NARROW or WIDE meets the Q2 criterion | 0.45 |
| 21 | (full) H2: the tier order beats every simpler order | 0.20 |
| 22 | (full) The site order has an area at least as high as the tier order's | 0.45 |
| 23 | (full) H3: the conviction rate in tier 4 is at most 5% | 0.65 |
| 24 | (full) At least 60% of the convictions are at the two statements of HRZ-01's blind spot | 0.50 |
| 25 | (module 2) Two reads by one model share more misses than the product of their miss rates | 0.70 |
| 26 | (module 2) D3: two models share less excess than one model twice | 0.50 |

Predictions 17 to 26 are scored only if their module runs.

## 14. Custody and frozen files

Never published: unit ids and sources, per-unit tiers and signals,
packs, reports, reviewers' verdicts and witnesses, judge records, the
probes, the reference tables, and which model each reader label stands
for. Published: this file, aggregates, and hashes.

Units do not leave the challenger's custody. Reviewers are sub-agents
that see one pack directory each, under HRZ-01's firewall brief. The
judge is HRZ-01's conviction rule run from HRZ-01's frozen file; it
writes only into this study's scratch directory. HRZ-01's custody is
read and never written.

Frozen before stage 0:

| Group | File | sha256, first 16 |
|---|---|---|
| Tracer, analysis, review | `hrz02_core.py` | `88a1c8be290040c5` |
| Tracer, analysis, review | `hrz02_analyze.py` | `af333ab235b5706d` |
| Tracer, analysis, review | `hrz02_review.py` | `d92d2f60d125e37d` |
| Tracer, analysis, review | `hrz02_lists.py` | `46ea2c2765b752cb` |
| Tracer, analysis, review | `hrz02_selftest.py` | `29b16466bcc5a8c6` |
| Tracer, analysis, review | `hrz02_ctl.py` | `cd38d433898051bf` |
| Tracer, analysis, review | `build_ref.sh` | `d356c3bbd19aab48` |
| Tracer, analysis, review | `hrz02_freeze.py` | `62e25944dcd5e61b` |
| Reader briefs and labels | `BRIEF-GUIDED.md` | `241297a8227def58` |
| Reader briefs and labels | `MODELS.txt` | `a6c9703249bf7b82` |
| Populations | `conf_ids.json` | `38f4fbea41a1a46e` |
| Populations | `conf_list.json` | `7e0a7835c92c25ab` |
| Populations | `lists.json` | `e71e05ac664b6660` |
| Populations | `dev_silent_list.json` | `dac4a0c3b10f89c1` |
| Populations | `dev_hit_list.json` | `5c419ecce0bccad7` |
| Reference tables | `ref/rec.pkl` | `dcc33e9d3148fdb3` |
| Reference tables | `ref/pan.pkl` | `e8cfb39b4987dc5d` |
| Reference tables | `ref/q1.pkl` | `c187141e1c1a8458` |
| Reference tables | `ref/q3.pkl` | `d6af370c40ebf9e2` |
| Reference tables | `ref/q4.pkl` | `181b1becb3d4893d` |
| Development runs | `run/dev_silent.jsonl` | `920f5ac56465eb39` |
| Development runs | `run/dev_hit.jsonl` | `15c191e4b8833f3b` |
| HRZ-01, read only | `hrz01/BRIEF-REVIEW.md` | `18258caf36427e23` |
| HRZ-01, read only | `hrz01/hrz01_review.py` | `26e4ae974208299d` |
| HRZ-01, read only | `hrz01/hrz01_core.py` | `e4e9336e636fe662` |
| HRZ-01, read only | `hrz01/hrz01_analyze.py` | `a101117cc8d64430` |
| HRZ-01, read only | `hrz01/test/world.pkl` | `51eb03eb2ae219ca` |
| HRZ-01, read only | `hrz01/test/truth2.json` | `21425cbe31762264` |
| HRZ-01, read only | `hrz01/test/review_sample.json` | `758b8204ce43cbd9` |
| HRZ-01, read only | `hrz01/test/review_judged.json` | `9e4f23974b010ef9` |
| HRZ-01, read only | `hrz01/run/test.jsonl` | `f993a86915eba8e4` |
| HRZ-01, read only | `hrz01/test_list.json` | `b7466e3b996faeaf` |
| HRZ-01, read only | `hrz01/a5_mech.json` | `8b65ae55e9e080b3` |
| HRZ-01, read only | `hrz01/a5_labels.json` | `ccdfab4220dad8e8` |

SHA-256 of the full list of file hashes (`HRZ-02-FREEZE.sha256`, in custody):
`57d2a8d4baf87f497747c20ed6407c39c96b10e3214f3091e004065be49911ef`

## 15. Beyond software

The mechanism has three parts, and none of them is about code.

1. **A mechanical check that can pass for the wrong reason.** It
   compares outcomes, so it is blind wherever a difference does not
   reach an outcome it reads.
2. **A cheap measurement of what the check exercised.** Not "did it
   pass" but: did the check touch the thing that changed, and did
   anything move underneath that the check never decided?
3. **An independent reasoner that must prove what it claims.** It is
   expensive, so it is sent only where part 2 says the pass is weak,
   plus a random sample of the rest so that the rule's own misses stay
   visible.

Where the same shape appears, as hypotheses and not results:

- **AI-generated research.** Mechanical checks: the code runs, the
  reported statistics recompute (statcheck; GRIM). The signal:
  intermediate tables that change between a claimed-equivalent rerun
  and the original while the headline number does not; claims that no
  recomputation touches. Escalate those to an independent re-analysis
  that must produce a number.
- **Business analysis.** The totals reconcile. The signal: components
  that moved in offsetting directions, and assumptions that no
  reconciliation exercises. Escalate to a reviewer who must show the
  input that changes the decision.
- **Agent execution claims.** "Tests pass." The signal: the tests never
  ran the changed code, or ran it and no assertion depends on what
  changed. Escalate to a reviewer who must run a failing case.
- **Complex decisions.** The recommendation is unchanged after new
  evidence. The signal: the valuation underneath moved and the
  threshold happened not to be crossed. That is the case to re-argue.

The development table already carries the warning for all four: the
signal works on honest mistakes and fails on a careful adversary, and
"the check exercised it and nothing moved" is not safety.

## 16. Limits

- **One program, one contract.** Every unit is a change to the same
  550-line program. Nothing transfers by argument alone.
- **No unit is a real-world defect.** The "natural" changes are
  mutations and one author's edits (§4). Whether the signal behaves the
  same on the mistakes people and models actually make is untested.
- **The confirmatory units are not a new population.** They are what
  a random sample left over, conditional on silence under one pool
  (§4). A result on them transfers to nothing else without a new test.
- **The yardstick is a reader.** On CONF, harm means "this reader
  proved it". Units it cannot convict count as not shown harmful. A
  gate can only be credited with what the reader finds. Stage 0 and
  the calibration units exist to bound this, and they do not remove it.
- **The rule's ordering is post hoc** on 41 units, with five of six
  convictions in one place. H2 and the site order are there to catch a
  gate that has only learned that place.
- **Stage 0 is clean on one side only.** Its positives are new; its
  negatives are 35 units the gate was shaped on. A gate that passes
  stage 0 has shown that missed harm carries its signals, and has not
  shown that harmless changes lack them.
- **The pool is unusually strong.** 83,714 probes from ten instruments
  is not what a project has. T1 is the only setting that resembles
  ordinary practice, and its truth is partly "not shown harmful".
- **Readers come from one vendor.** Model diversity here is diversity
  within a family. Arm X is the honest version of that test and is not
  part of this registration.
- **Small counts.** About 14 convictions are expected among 99 units
  (HRZ-01: 14.6%, interval 5.6 to 29.2%). Only large effects will be
  visible, and the Q2 criterion can turn on one unit.
- **Pack effects.** A reader's verdict on a unit may depend on its
  neighbours in the pack. Packs are random, so this adds noise and not
  bias toward a tier; a deployed gate would send only escalated units.
- **The judge does not fix the hash seed.** It is HRZ-01's rule,
  unchanged. A witness whose outcome depends on the seed could be
  judged differently on another day. None has been seen.
- **Token counts leave out orchestration**, in every arm alike.
- **The tracer is specific to this language and this kind of change.**
  It needs a reference version with the same function names. The
  dozen units it cannot compare go to tier 2 by rule.

## 17. Run order

1. Freeze: this file and the files of §14, committed and pushed.
2. Stage 0 (`hrz02_analyze.py stage0`). Results appended as §18.1.
3. P0: tracer on CONF; tier counts and checks only.
4. P1: draw K; build packs; arms A and B; judge; arm C if the token
   rule allows; judge.
5. Apply G0 to G4. Append the pilot's results as §18.2. Report to the
   owner with the evidence and a recommendation. **Stop.**
6. Only on the owner's decision: Module 1 (census or reduced), then
   the modules the owner chooses.

## 18. Results

None yet.

(The line above is as frozen. Results are appended below in the order
they were produced. Nothing above this point is edited.)

### 18.1 Stage 0: the gate against known truth (2026-12-12)

Run once from the frozen files, with nothing else on the machine.
Output hashes (custody): `out/stage0.json` `9fa405c20c72ddee`,
`out/stage0.log` `9862752dd802ccdb`. Development units only. No
confirmatory unit had been traced when this was written.

**Registered tests.**

| Test | Result | Outcome |
|---|---|---|
| Z1 | Under T1 the tier order's area is 0.702 [0.610, 0.785] | Holds |
| Z2 | Best simpler order under T1: defect history, 0.618 [0.557, 0.674]. Gate minus it: +0.084 [−0.001, +0.172] | Does not hold. The interval includes zero: a tie, and a tie goes to the simpler order |
| Z3 | Under T1, 26 of the 35 units in tier 4 are known harmful (weighted share 45.8%) | Fails. The limit was 10% |
| Z4a | 8 of 28 near misses are in tier 1 (29%) | Fails. Half were needed |
| Z4b | 6 of 28 near misses are in tier 4 (21%) | Fails. The limit was 10% |
| G0 | Z1 holds. The near-miss route also passes, exactly at its threshold: 8 of 28 against 5 of 35 | Passes |

**All five thin pools.** In every pool the negatives are the same 35
read units that were not convicted (weight 140/41 each).

| Pool | Probes | Known harmful and silent on it | Tier order's area | Best simpler order | Gate minus it | NARROW holds | WIDE holds | Units escalated, NARROW / WIDE | Known-harmful share of tier 4 |
|---|---|---|---|---|---|---|---|---|---|
| T1 suite | 1,771 | 151 | 0.702 [0.610, 0.785] | Defect history 0.618 | +0.084 [−0.001, +0.172] | 40 (26%) | 121 (80%) | 23% / 67% | 45.8% |
| T2 suite and panel | 6,364 | 64 | 0.691 [0.580, 0.790] | Defect history 0.678 | +0.012 [−0.076, +0.101] | 21 (33%) | 44 (69%) | 23% / 55% | 36.9% |
| T3 and hand-written queries | 7,408 | 17 | 0.803 [0.636, 0.910] | Defect history 0.813 | −0.009 [−0.096, +0.085] | 7 (41%) | 13 (76%) | 23% / 50% | 10.5% |
| T4 random 2% | 1,712 | 54 | 0.663 [0.537, 0.781] | Defect history 0.643 | +0.021 [−0.107, +0.147] | 13 (24%) | 38 (70%) | 21% / 52% | 32.5% |
| T5 one generator | 17,822 | 32 | 0.807 [0.687, 0.902] | Defect history 0.692 | +0.115 [−0.014, +0.255] | 9 (28%) | 29 (91%) | 19% / 52% | 5.1% |

Shares of units are weighted. The gate's area beats coverage of the
change ("reach") with an interval above zero in T2, T3 and T5, and not
in T1 (+0.112 [−0.005, +0.215]) or T4. It beats change size, exact
difference, boundary difference and the a-priori BROAD rule in every
pool.

**With the six convicted units left out (T1).** Tier order 0.665
[0.570, 0.753]. The best simpler order is then coverage, 0.627; gate
minus it +0.039 [−0.068, +0.136]. Defect history falls to 0.568, which
shows how much of its area was those six units.

**Near misses.** 28 harmful units that the whole pool hit at most 10
times, tiered without their own hitting probes, against the 35:

| | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Near misses (28) | 8 | 13 | 1 | 6 |
| Read, not convicted (35) | 5 | 9 | 11 | 10 |

Tier order's area 0.650 [0.512, 0.783]; coverage 0.648; exact
difference 0.618. With thresholds of 1, 2, 5, 20, 50 and 100 hits the
tier-1 share is 40%, 31%, 30%, 34%, 42% and 51%.

**What the registered results say.**

1. **The gate has signal.** In all five pools the lower end of the
   interval is above 0.5. Harmful changes that a pool misses do carry
   the signals the gate looks for more often than the 35 do.
2. **A simpler method ties it.** Against defect history the interval
   includes zero in every pool; with the six convicted units left out,
   coverage ties it instead. By the rule fixed in §8.3 the simpler
   order is the result. The gate has not earned its complexity here.
3. **"Inert" is false confidence.** With only the project's own tests,
   26 harmful units ran completely, changed nothing that the tracer
   saw, and passed. That is 17% of the harm the suite missed, and
   tier 4 is barely safer than not looking (45.8% harmful against a
   weighted base rate of 58%).
4. **The narrow gate is precise and misses most.** Under T1 tier 1 is
   84% harmful, and it holds 26% of the missed harm. Most missed harm
   (54%) sits in tier 2: the pool never fully exercised the change.
5. **Stage 0 cannot answer Q2.** With a thin pool more than half of
   the silent units are harmful, so reading everything is already
   efficient. The question of saving is about a strong pool, where
   harm is rare, and that is the confirmatory set.

**Post hoc, and labelled so.** These were not registered. They come
from `tmp/posthoc_stage0.py`, written after the results above, on the
same development units.

| Known-harmful share (weighted) | Tier 1 | Tier 2 | Tier 3 | Tier 4 | All |
|---|---|---|---|---|---|
| T1 | 84% | 65% | 11% | 46% | 58% |
| T2 | 78% | 36% | 5% | 37% | 40% |
| T3 | 61% | 15% | 0% | 11% | 21% |
| T4 | 65% | 42% | 5% | 33% | 36% |
| T5 | 67% | 37% | 8% | 5% | 28% |

- **The safest tier is not "inert". It is "surface".** Under T1, 4 of
  151 harmful units are in tier 3 and 26 are in tier 4, while the 35
  split 10 and 9. A change whose effect the probes saw at the surface,
  many times, and never once judged wrong is far more likely harmless
  than a change they saw nothing of. The registered order has tiers 3
  and 4 the wrong way round.
- An order with those two swapped (1, 2, 4, 3; "order R") has area
  0.740 under T1 against 0.702, and is higher in four of five pools
  (differences +0.04 to +0.07, intervals above zero; T5 −0.01). It was
  chosen after seeing these numbers, so on these units it proves
  nothing. Addition A registers it for the confirmatory units.
- **Changes the tracer cannot measure are almost always harmful**
  among those a thin pool misses: 23 against 1 under T1, 12 against 1
  among the near misses. The kind of change is itself a signal, and a
  free one.
- The negatives are the same 35 units throughout. What is new in each
  row is where the harmful units fall.

**Predictions 1 to 7** (§13): outcomes 1, 0, 0, 0, 0, 0, 1. Brier
score 0.141. The forecast gave even odds that a simpler order would
match the tier order on area (none did) and near-even odds to Z4a and
Z4b (both failed).

## 19. Additions after the freeze

**A. A post hoc order, registered after stage 0 and before any
computation on the confirmatory units (2026-12-12).**

Stage 0 suggested that tier 3 is safer than tier 4 (§18.1). The
registered gate, its operating points, criteria G0 to G4, hypotheses
H1 to H4 and the Q2 criterion are not changed. Added for the full
experiment, if it runs:

- **Order R**: tiers 1, 2, 4, 3. Reported beside the registered orders
  with its area, its difference from the registered tier order, and
  the convictions in tiers 3 and 4. It enters no registered test and
  is labelled post hoc wherever it appears.
- Prediction 27: order R's area on the confirmatory units is at least
  the registered tier order's. Probability 0.60.
- Prediction 28: no confirmatory unit in tier 3 is convicted.
  Probability 0.65.

The analysis file gained this order and nothing else:
`hrz02_analyze.py` is now `856c6b1cc05fb4f9` (was `af333ab235b5706d`;
stage 0 ran on the frozen one). The pilot is not affected.

### 18.2 Pilot, step P0: the tracer on the confirmatory units (2026-12-12)

Appended after §19 because the file is append-only. The frozen tracer
ran on the 99 CONF units with nothing else on the machine. Only counts
were read, as §9.1 says. No reviewer has seen these units.

| | Count |
|---|---|
| Units traced | 99 of 99 |
| Probe outcomes | 8,191,458 |
| Probes with a hit | 0 |
| Hit bits that differ from HRZ-01's record | 0 |
| Reach verdicts that differ from HRZ-01's record | 1 |
| Reach verdict: verified / partial / not reached / not measurable | 81 / 8 / 5 / 5 |
| Shared module state differs | 2 |

| Tier | Units | Share | Read HELD units in HRZ-01 (41), for comparison |
|---|---|---|---|
| 1 STATE | 31 | 31.3% | 11 (26.8%) |
| 2 UNTESTED | 13 | 13.1% | 9 (22.0%) |
| 3 SURFACE | 33 | 33.3% | 11 (26.8%) |
| 4 INERT | 22 | 22.2% | 10 (24.4%) |

**G1 passes.** Tier 1 holds 31.3% of the confirmatory units; the
registered window is 8% to 50%. NARROW would read 31 units and WIDE 44.
Prediction 8 (tier 1 between 15% and 40%) came true.

**Three consistency patterns needed an explanation (G3).** Each was
diagnosed by counts and structural facts only: no unit's text, name or
id was read, and no unit leaves the confirmatory set.

1. *A signal on a probe that ran no watched line* (574 boundary and 759
   state differences, on 2 units). In both units the change removes
   code and leaves no executable changed line: two lines of the
   original are replaced by one line that compiles to nothing. HRZ-01's
   reach rule, kept here unchanged, then watches the nearest earlier
   line that has code, and that line is not where the removed code used
   to run. The state and boundary signals are right. Reach is
   understated. Extent: reach is measured wholly on an untouched line
   for 3 of the 99 confirmatory units and partly for 2 more; among the
   482 traced development units, for none wholly and for 1 partly. So
   the reach verdict, tier 2 and the "reach" order can be wrong for at
   most 5 confirmatory units. Tiers stay as the registered rule
   assigns them.
2. *A public difference where HRZ-01 recorded no exact difference* (281
   probe outcomes, on 4 units). On 3 units (258 outcomes) the unit
   returns the same dictionary with its keys in another order. This
   tracer's canonical form keeps key order; HRZ-01's exact form sorts
   keys. All 258 vanish when key order is ignored. A caller that
   iterates or serializes the result can see the difference; no HRZ-01
   instrument could. Whether it breaks a contract-level answer is for
   a reader and the judge. No development unit shows it (0 of 482), so
   the confirmatory set holds a kind of change that development never
   met. The other 23 outcomes sit on one unit and belong to pattern 3.
3. *An HRZ-01 exact difference that this run does not reproduce* (54 of
   3,345, on 3 units). Hash-seed dependence, as in HRZ-01's block H.
   HRZ-01's own comparison, recomputed on these units under seeds 0, 1,
   2, 3 and two unset seeds, gives different sets from seed to seed.
   Under seed 0 it agrees with this run on every probe of all six
   affected units. Under no seed is there a decision-level difference.
   This closes the first open item of HRZ-01's H.4 for the recorded and
   panel calls: among the 99 unread units, 3 have seed-dependent exact
   differences and none has a seed-dependent hit.

**G3, confirmatory part: passes.** No traced hit on a silent unit, and
every pattern is explained. The pilot part (no decoy convicted) is in
§18.3.

### 18.3 Pilot, step P1: readers on the calibration pack (2026-12-12)

The pack was drawn by the registered seed from the registered pools (28
near misses, 18 read decoys): five K+ units and one decoy. Its files
were hashed before any reader started. Each arm got its own copy and
ran as an isolated reader with HRZ-01's blind brief, word for word.

| Arm | Reader | K+ convicted, of 5 | K+ called harmless | Harmful verdicts the judge did not confirm | The decoy | Tokens | Per unit | Wall time |
|---|---|---|---|---|---|---|---|---|
| A | M1, blind | 5 | 0 | 0 | Harmless | 100,199 | 16,700 | 28 s |
| B | M2, blind | 5 | 0 | 0 | Harmless | 118,194 | 19,699 | 85 s |
| C | M1 with reports | Not run | | | | | | |

- **Arm C did not run.** The rule was twice A's tokens plus B's at most
  250,000; 2 × 100,199 + 118,194 = 318,592. The pilot spent 218,393
  tokens, inside its 150,000 to 250,000. Whether a mechanical report
  helps a reader is therefore untested.
- The judge is HRZ-01's, unchanged. It confirmed all ten harmful
  verdicts: on each witness the unit gives a wrong contract-level
  answer and the reference the right one.
- The two readers convicted the same five units and cleared the same
  decoy. Neither missed anything, so the pilot says nothing about
  correlated misses: there are no misses to correlate.

Readings, in order of weight.

1. **The yardstick works on natural near misses.** M1 convicted five of
   five units that 83,714 probes hit at most ten times. With five of
   five, the one-sided 95% lower bound on its sensitivity for such
   units is 0.55. Units that no probe hits may be harder; the pilot
   does not show that they are not.
2. **Five units are closer to three cases.** Three of the five K+ units
   make closely related changes, and both readers proved all three
   with the same kind of witness. The draw followed the registered
   seed; the near-miss pool clusters.
3. **The smaller model matched the larger and was not cheaper.** M2
   gave the same six verdicts with 18% more tokens and three times the
   wall time. Tokens are the harness's totals per reader; no price is
   compared.
4. **A read may cost per pack more than per unit.** HRZ-01's packs of
   eight averaged 98,858 tokens (11 packs). This pack of six cost
   100,199. One pack cannot separate two explanations: a fixed cost per
   pack (the contract and the reference are read once and carried
   through every turn), or harmful units costing more to read (5 of 6
   here, 33 of 88 there). If it is the first, larger packs would make
   reading everything cheaper with no gate at all. §10 does not test
   that.
5. **The gate saves tokens, not time.** A reader finished six units in
   28 seconds. The tracer needed 49 CPU-minutes for the 99 confirmatory
   units (30 seconds a unit, about a quarter of an hour on this
   machine), nearly all of it on the large query groups. On the
   recorded test-suite calls alone it needs 0.3 seconds a unit.

### 18.4 Criteria, predictions and the recommendation (2026-12-12)

| Criterion | Result | Evidence |
|---|---|---|
| G0 discrimination | Passes | Z1 holds: tier area 0.702 [0.610, 0.785] under T1 (§18.1) |
| G1 room to save | Passes | Tier 1 holds 31.3% of the confirmatory units (§18.2) |
| G2 the yardstick works | Passes | Arm A convicts 5 of 5 |
| G3 instruments sound | Passes | Confirmatory units: no hit, three patterns explained (§18.2). Pilot: no decoy convicted |
| G4 affordable | **Fails** | 104 units × 16,700 tokens = 1,736,800, over 1,500,000 |

G4 fails on the letter of its rule, and the rule is applied as written.
A reader should know its weakness: it projects from tokens per unit,
and the pilot pack had six units where a census pack has eight. Counted
per pack, 13 packs at 100,199 come to 1.30M, inside the limit. That
reading is post hoc and changes nothing below.

**Module rules (§9.3).** The diversity module would use M2: arm B
convicted 5 of 5, and the rule asked for 2. The guided module is not
recommended: its condition needs arm C, which did not run. That is an
absence of evidence, not a finding against reports.

**Predictions 8 to 16** (§13):

| # | Statement | Probability | Outcome |
|---|---|---|---|
| 8 | Tier 1 holds 15% to 40% of the confirmatory units | 0.65 | True (31.3%) |
| 9 | Arm A convicts at least 3 of 5 | 0.70 | True (5) |
| 10 | Arm B convicts fewer than arm A | 0.60 | False (5 and 5) |
| 11 | Arm B convicts at least 2 of 5 | 0.55 | True (5) |
| 12 | Arm C convicts at least as many as arm A | 0.65 | Not scored: C did not run |
| 13 | Arm C uses at most 85% of arm A's tokens | 0.35 | Not scored |
| 14 | No arm calls the decoy harmful | 0.85 | True |
| 15 | Arm C runs | 0.60 | False |
| 16 | All of G0 to G4 pass | 0.35 | False (G4) |

Brier score on the seven scored: 0.183. On all fourteen scored so far
(with §18.1): 0.162. The forecast underrated both readers and
underrated what a read costs.

**Recommendation under the registered rule: the reduced design of
§10.1.** G4 alone fails, and §9.3 fixed what follows from that. The
reduced design reads every tier-1 unit (31), a simple random sample of
30 of the other 68, and five blinded controls: 66 units in 9 packs.
Projected cost 0.8M to 1.1M tokens (HRZ-01's rate per unit, this
pilot's rate per pack, this pilot's rate per unit). The census would be
104 units in 13 packs, 1.3M to 1.7M on the same three rates.

What the reduced design can and cannot show:

- It tests H1: whether tier 1 holds more convictions than its share of
  units. It gives the conviction rate inside and outside tier 1, and
  the gate's recall with a wide interval.
- It cannot settle H2, the gate against simpler orders. Stage 0 left
  exactly that open: the gate tied with defect history.
- It can refute the Q2 criterion and cannot establish it. If every
  conviction fell in tier 1 and none among the 30 sampled, up to four
  convictions among the 68 would still be compatible with the sample
  (exact, 95%). Showing 90% recall would then need 36 convictions in
  tier 1, which has 31 units. Only the census measures reading
  everything. The difference is four packs, about 0.4M tokens.

**What the evidence supports today, with no further tokens:**

- A passing change whose effect the probes saw inside the function,
  with no answer moved, is a usable trigger: under a project's own
  tests 84% of such units were known harmful, against 58% of all
  passing units (§18.1).
- "Every probe passed and nothing differed" is not evidence of safety
  when the probes are a project's own tests: 46% of such units were
  known harmful (§18.1). The gate cannot be used to stop.
- Defect history by location did about as well as the gate at ranking.
  A tie goes to the simpler method.
- A blind reader finds near misses reliably and quickly (§18.3).

**Proposed, not registered, and run only if the owner asks:** a
pack-size check on development units with known truth (the same units
read in packs of 8 and in one larger pack). If sensitivity holds in
larger packs and cost is per pack, reading everything gets cheaper by
the pack ratio with no gate. That is the simple alternative most
likely to beat intelligent escalation on tokens, and the registered
design does not include it.

**The pilot stops here.** Nothing in §10 or §11 runs without the
owner's decision. No confirmatory unit has been read.

### 18.5 Custody after the pilot

Custody only; hashes are the first 16 of the SHA-256.

| File | Hash |
|---|---|
| `run/conf.jsonl` (the tracer on the 99 confirmatory units) | `2a15e0c18c15d22d` |
| `out/checks_conf.log` | `89f8f36391e1bd20` |
| `out/gate_conf.json` (tiers per unit; only counts have been read) | `b50617dd94b87fb5` |
| `pilot/sample.json` (the calibration pack) | `68bc06743b4b2bb5` |
| `pilot/packs.sha256` (every pack file, before the readers) | `46568f7cd150df9d` |
| `pilot/judged_A.json`, `pilot/judged_B.json` | `26adb22ae3de5807`, `26adb22ae3de5807` |
| `pilot/tokens.json` | `2458579441eb4b0b` |
| `out/pilot.json` | `b7499a8f16a6cf0c` |

The diagnosis scripts of §18.2 printed counts and structural facts
only. One of them listed the first eight keys of the tier file, which
are unit ids, on the challenger's own console; no tier, verdict or
code was shown with them.

### 19.B Addition B: the owner's decision, a pack-size check, and the census (2026-12-12)

Registered after the pilot report and before any further read. Nothing
above is edited.

**B.1 The decision.** The owner was shown §18.4, asked which design the
challenger recommends, and was told: a pack-size check first, then the
census, not the reduced design. The owner's answer was to run that
recommendation. This overrides what §9.3 derives from G4. G4's failure
stays in the record. G4 guarded the budget, and the budget is the
owner's; no test of the gate depends on it. The reasons given to the
owner: the reduced design can refute the Q2 criterion and cannot
establish it (§18.4), and the simple alternative most likely to beat
the gate on tokens, larger packs, was not in the design.

**B.2 The pack-size check.** No confirmatory unit is involved.

- Units: the sixteen calibration units of module 2's registered draw
  (thirteen known-harmful near misses and three decoys), which neither
  the pilot nor the census uses.
- Arm P8: reader M1, HRZ-01's blind brief, two packs of eight.
- Arm P16: reader M1 in a fresh context, the same brief, one pack of
  sixteen. The units, their labels and their order are the same as in
  P8. Only the pack boundary differs.
- The judge is HRZ-01's, unchanged. Tokens and time are the harness's
  totals per reader, as in the pilot.

*The rule, fixed now.* The census uses packs of sixteen if all four
hold, and packs of eight as registered otherwise:

1. P16 convicts at least as many of the thirteen as P8, less one.
2. P16 calls at most one more known-harmful unit harmless than P8.
3. P16 convicts no decoy.
4. P16's tokens are at most 75% of P8's.

*A stop.* If P8 convicts fewer than eight of the thirteen, or convicts
a decoy, the census does not start and the owner gets a report: such a
reader would measure itself, not the gate.

*What the check cannot see.* With thirteen units it catches only a
large loss. If P8 convicts all thirteen, a reader whose sensitivity in
a pack of sixteen is 0.95 passes condition 1 with probability 0.87, at
0.9 with 0.62, at 0.8 with 0.23, at 0.7 with 0.06. The units are near
misses, which are easier than units that no probe hits. B.3 adds
controls inside the census for that reason.

*A by-product.* The same thirteen units are read twice by one model.
The joint misses are reported against the product of the miss rates
(§11, D1). Pack size differs between the two reads, so this is not a
clean same-model-twice comparison and is labelled as confounded.

**B.3 The census.** Module 1 of §10.1 as registered, with these points
fixed now:

- With packs of eight: the registered sample, unchanged (99
  confirmatory units and five controls, 104 units, 13 packs).
- With packs of sixteen: the registered sample in its registered
  order, plus eight extra blinded controls placed at seeded random
  positions: the seven near misses that nothing else uses and one more
  decoy. That is 112 units in seven packs, with ten known-harmful
  controls and three decoys. H4 is still judged on the registered five;
  the extra eight are reported beside it.
- Readers run a few at a time. The tracer does not run during reads.
- A gate's token cost is its number of units times the census's
  measured tokens per unit read, as §10.1 says.
- Hypotheses H1 to H4, the Q2 criterion, the orders, order R and
  predictions 17 to 24, 27 and 28 are as registered.
- If the census's known-harmful controls show a loss (fewer than seven
  of ten convicted with packs of sixteen), the result is reported as a
  census by a weakened reader. Nothing is re-read to repair it.

**B.4 Predictions.**

| # | Statement | Probability |
|---|---|---|
| 29 | P8 convicts at least 11 of the 13 | 0.75 |
| 30 | P16 convicts at least P8's count less one | 0.75 |
| 31 | P16's tokens are at most 75% of P8's | 0.55 |
| 32 | The rule selects packs of sixteen | 0.40 |
| 33 | No decoy is convicted in the check | 0.90 |

**B.5 Files added (custody; first 16 of the SHA-256).**

| File | Hash |
|---|---|
| `hrz02_packsize.py` (repacking, the extra controls, the rule) | `e328d5f1b755c43d` |
| `packsize/sample8.json`, `packsize/sample16.json` | `a78a8c7abdc2d0da`, `82d182f274d4269b` |
| `census/sample8.json` (the registered draw), `census/sample16.json` | `35227f36de80a306`, `8baf5db2df8e2329` |

The frozen scripts are not changed. Both census samples exist before
the check runs, so the rule only chooses between them.

### 18.6 The pack-size check (2026-12-12)

Run as §19.B.2 fixes it, on sixteen development units with known
truth. Recorded here before the census starts.

| Arm | Packs | Known-harmful convicted, of 13 | Called harmless | Harmful verdicts not confirmed | Decoys convicted, of 3 | Tokens | Per pack | Per unit | Reader time |
|---|---|---|---|---|---|---|---|---|---|
| P8 | 2 of 8 | 13 | 0 | 0 | 0 | 196,951 | 98,476 | 12,309 | 164 s and 45 s |
| P16 | 1 of 16 | 13 | 0 | 0 | 0 | 108,993 | 108,993 | 6,812 | 60 s |

**The rule selects packs of sixteen.** All four conditions hold: P16
convicts as many as P8, calls no known-harmful unit harmless, convicts
no decoy, and uses 55% of P8's tokens (the limit was 75%). The stop
does not apply. The census therefore uses the 112-unit sample in seven
packs (§19.B.3).

**A read costs per pack.** Four packs of M1 are now on record with
this brief: 100,199 tokens for six units, 100,813 and 96,138 for eight,
108,993 for sixteen. Doubling the pack added about 10%. Going from
eight to sixteen units cost about 1,300 tokens a unit; the rest, close
to 90,000 tokens, is paid once per pack whatever it holds. HRZ-01's
"12,400 tokens per unit" was this fixed cost divided by eight.

What follows from that, and what does not:

- On these units a larger pack is the cheapest way to read everything:
  45% fewer tokens, no gate, no loss on thirteen near misses.
- The limit of §19.B.2 stands. Thirteen near misses cannot show a small
  loss, and they are easier than units no probe hits. The census
  carries ten known-harmful controls to check it there.
- A gate saves packs, not units. With packs of sixteen, reading only
  tier 1 (31 units) is two packs against seven.
- Packs larger than sixteen were not tried. Nothing here says where the
  saving ends or where sensitivity starts to fall.

**Same model twice** (confounded with pack size, §19.B.2): both reads
convicted all thirteen. No miss, so no measure of shared misses.

**Predictions 29 to 33:** all true (P8 convicted 13; P16 13; token
ratio 0.55; packs of sixteen selected; no decoy convicted). Brier
0.140. The forecast gave the rule only 0.40 to select sixteen.

Custody: `packsize/packs.sha256` `e77e203fdc847a6e` (every
pack file, before the readers), `packsize/judged_P8.json`
`1f31015acad770fd`, `packsize/judged_P16.json`
`1f31015acad770fd`, `packsize/tokens.json`
`f4c26a425d67e500`, `packsize/check.json`
`c1fa99a56635de8b`, `census/packs.sha256`
`06ea78d675978e95` (the census packs for both sizes, built
before the check reported).

### 18.7 The census (2026-12-12)

**The registered answer to Q2 is no, and a simpler method ties.** No
operating point of the gate meets the criterion of §10.3: NARROW holds
five of the six convictions (83%, the bar is 90%) in 31% of the units.
The tier order has the highest area of all orders, 0.785, but its lead
over defect history (0.707) is +0.078 [-0.109, +0.299]. By §10.3 that
is a tie, and a tie goes to the simpler method. H1 holds: the top tier
is enriched, 5 of 31 against 1 of 68. The cheapest way found to read
everything was not a gate but a larger pack (§18.6).

**What ran.** 112 units in seven packs of sixteen: the 99 confirmatory
units and thirteen blinded controls (§19.B.3). Reader M1, HRZ-01's
blind brief verbatim, one isolated reader per pack. Every pack file was
hashed before the reads and every reader's deliverable before judging.
The judge is HRZ-01's, unchanged. The frozen analysis ran before the
convictions were located in the code.

**Verdicts and the judge.**

| | Count |
|---|---|
| Confirmatory units read | 99 |
| Reader: harmful / harmless / unsure | 10 / 88 / 1 |
| Harmful verdicts the judge confirmed (**convictions**) | **6** (6.1% [2.3, 12.7]) |
| Harmful verdicts the judge did not reproduce | 3 |
| Harmful verdicts the judge could not judge | 1 |

In the three that were not reproduced, the unit's raw result differs
from the reference's and the contract-level answer does not. The one
that could not be judged calls an internal function for which the
judge has no contract-level question; there the unit raises an error
where the reference returns. It is not a conviction, and it is carried
through a sensitivity analysis below.

**Controls.** H4 is judged on the registered five: 3 of 3 known-harmful
controls convicted, 0 of 2 decoys. With the eight extra controls: 10 of
10 and 0 of 3. The stop of §19.B.3 (fewer than seven of ten) does not
apply. Ten of ten bounds the reader's sensitivity on near misses at
0.74 or more (one-sided 95%); it says less about units no probe hits.

**By tier.**

| Tier | Units | Convicted | Rate [95%] |
|---|---|---|---|
| 1 STATE | 31 | 5 | 16.1% [5.5, 33.7] |
| 2 UNTESTED | 13 | 0 | 0% [0, 24.7] |
| 3 SURFACE | 33 | 1 | 3.0% [0.1, 15.8] |
| 4 INERT | 22 | 0 | 0% [0, 15.4] |
| Tiers 2 to 4 | 68 | 1 | 1.5% [0.0, 7.9] |

**Hypotheses.**

| | Result | Evidence |
|---|---|---|
| H1 enrichment | **Holds** | 5 of 31 against 1 of 68; one-sided Fisher p = 0.011 |
| H2 against simpler triggers | **Fails: a tie** | Tier area 0.785 [0.600, 0.896]; best alternative, defect history, 0.707 [0.459, 0.957]; difference +0.078 [-0.109, +0.299] |
| H3 false confidence | Expectation met at the point only | Tier 4: 0 of 22 convicted; the interval reaches 15.4% |
| H4 controls | Holds | 3 of 3 and 0 of 2 |

**The Q2 criterion** (at least 90% of the convictions in at most 50% of
the units). With six convictions, 90% means all six. NARROW: 5 of 6 in
31 units. WIDE: 5 of 6 in 44 units. Neither meets it. No simpler order
meets it either; the first half of each order holds, in expectation:

| Order | Area [95%] | Found in the first 31 / 44 / 49 units | Tier area minus this [95%] |
|---|---|---|---|
| Tier (the gate) | 0.785 [0.600, 0.896] | 5.00 / 5.00 / 5.15 | |
| Defect history | 0.707 [0.459, 0.957] | 3.68 / 4.12 / 4.30 | +0.078 [-0.109, +0.299] |
| Broad | 0.618 [0.577, 0.663] | 2.42 / 3.43 / 3.82 | +0.167 [-0.007, +0.281] |
| Exact difference | 0.591 [0.367, 0.777] | 2.53 / 3.59 / 4.00 | +0.194 [-0.113, +0.498] |
| Infection | 0.570 [0.346, 0.755] | 2.34 / 3.32 / 3.70 | +0.215 [-0.093, +0.517] |
| Reach | 0.563 [0.396, 0.771] | 2.64 / 3.28 / 3.53 | +0.222 [0.000, +0.443] |
| Survival | 0.503 [0.258, 0.758] | 2.00 / 2.00 / 2.00 | +0.282 [+0.050, +0.505] |
| Size | 0.457 [0.427, 0.483] | 1.52 / 2.37 / 2.70 | +0.328 [+0.143, +0.442] |
| Random | 0.500 | 1.88 / 2.67 / 2.97 | |

The gate beats change size and survival with intervals above zero. It
does not beat defect history, exact difference, infection or reach.

**Cost.** The census used 745,768 tokens for 112 units: 6,659 a unit,
106,538 a pack, 436 seconds of reader time in all. The registration
projected 1.29M in thirteen packs of eight; packs of sixteen cut that
by 42%. A gate's cost by the registered rule (units times tokens per
unit):

| Operating point | Units | Tokens | Convictions | Of the six | Per 100,000 tokens |
|---|---|---|---|---|---|
| NARROW (tier 1) | 31 | 206,417 | 5 | 83% | 2.42 |
| WIDE (tiers 1, 2) | 44 | 292,978 | 5 | 83% | 1.71 |
| BROAD (tiers 1 to 3) | 77 | 512,712 | 6 | 100% | 1.17 |
| Read everything | 99 | 659,201 | 6 | 100% | 0.91 |

NARROW finds five of six for 31% of the tokens. That is a real saving
and it is below the registered bar. Counted in packs, which is how a
read is paid for (§18.6), tier 1 fits in two packs against seven. The
tracer costs no tokens and 49 CPU-minutes on these units (§18.3); the
whole census took about seven minutes of reading. On this program the
gate saves tokens and not time.

**The gate and defect history, side by side** (post hoc, descriptive).
Defect history flags a unit that changes a function in which HRZ-01
convicted something: two functions, eleven confirmatory units.

| | Units | Convicted |
|---|---|---|
| Tier 1 and defect history | 9 | 3 |
| Tier 1 only | 22 | 2 |
| Defect history only | 2 | 0 |
| Neither | 66 | 1 |

Defect history is the sharper list: 11 units, 3 convictions. Nine of
its eleven are also tier 1. The gate adds 22 units and two convictions
in a function with no conviction on record, which a history list
cannot rank early. Outside the two known functions the gate's
enrichment keeps its direction (2 of 22 against 1 of 66) and is not
significant alone (two-sided Fisher p = 0.15). Three of the five
convictions behind H1 sit where history already pointed.

**Against HRZ-01's audit, and its projection resolved.** HRZ-01 read a
random 41 of the 140 silent held-out units and convicted six (14.6%).
The census read the other 99 and convicted six (6.1%); two-sided Fisher
p = 0.11. All 140 are now read: **12 convicted, 8.6%.** That is inside
the interval HRZ-01 gave (8 to 41 units); its point projection of
about 20 was too high.

The gap is composition, not pack size (post hoc). HRZ-01's sample held
five units that change the two statements of its blind spot, and all
five were convicted. The 99 hold one such unit, also convicted. Away
from those two statements the rates are 1 of 36 in HRZ-01 (packs of
eight) and 5 of 98 here (packs of sixteen). A cluster found in a sample
is denser in that sample than outside it; HRZ-02's forecasts leaned on
it (below).

**Where the six sit.** Three are in the witness search, the function of
HRZ-01's blind spot: one at one of its two statements, two at other
statements. Two are different changes to one check in another function.
One is in a third function, in tier 3. Details are custody.

**Order R (post hoc, Addition A) is refuted.** Area 0.746 [0.489,
0.896]; R minus the registered order, -0.039 [-0.139, 0.000]. Tier 3
holds one conviction and tier 4 none: stage 0's hint that tier 3 is
the safer of the two did not carry over.

**Sensitivity: the claim that could not be judged** (post hoc). Counted
as a seventh conviction, it sits in tier 4. Then: H1 5 of 31 against 2
of 68, p = 0.030; NARROW holds 71%; tier 4 has 1 of 22 (4.5% [0.1,
22.8]); tier area 0.687 [0.428, 0.880] against defect history 0.671,
difference +0.016 [-0.186, +0.247]. H1 survives. The gate's lead over
defect history all but disappears, and "inert" has a possible harmful
unit in it.

**Predictions.**

| # | Statement | Probability | Outcome |
|---|---|---|---|
| 17 | Between 8 and 22 convictions | 0.70 | False (6) |
| 18 | H1 holds | 0.55 | True |
| 19 | NARROW meets the Q2 criterion | 0.30 | False |
| 20 | NARROW or WIDE meets it | 0.45 | False |
| 21 | H2 holds | 0.20 | False |
| 22 | Defect history's area is at least the tier order's | 0.45 | False |
| 23 | H3: at most 5% in tier 4 | 0.65 | True |
| 24 | At least 60% of convictions at the two blind-spot statements | 0.50 | False (1 of 6) |
| 27 | Order R's area is at least the tier order's | 0.60 | False |
| 28 | No tier-3 unit is convicted | 0.65 | False |

Brier 0.238 on these ten, barely better than saying 0.5 throughout
(0.250). Predictions 25 and 26 are not scored; module 2 did not run.
On all 29 scored predictions of HRZ-02: 0.184. The misses share a
cause. The forecasts expected more convictions, and expected them at
the blind spot, because HRZ-01's sample had that cluster.

**What the experiment answers.**

1. *Can mechanical evidence say when passing is not enough?* It can
   rank. Among units that every probe passed, 16.1% of the gate's top
   tier was convicted against 1.5% of the rest, on units fixed before
   the gate was run on them. It cannot clear: one conviction in six
   lies outside tiers 1 and 2, and the interval for tier 4 reaches
   15%.
2. *Comparable detection for substantially fewer resources?* Not by
   the registered bar. Escalating tier 1 alone finds 83% of what
   reading everything finds for 31% of the tokens.
3. *Against simpler alternatives.* Defect history ties with the gate on
   the registered measure. The largest saving in the whole study came
   from the simplest change, a larger pack: 42% to 45% fewer tokens,
   and no loss on 23 known-harmful units read in packs of sixteen.
4. *Does intelligent escalation beat reviewing everything?* Here, no.
   Reading everything took 0.75M tokens and seven minutes and found
   one unit the narrow gate would have skipped. Escalation pays when a
   read is dear against the cost of a miss. It was not dear here.
5. *False positives and false confidence.* Readers called ten
   confirmatory units harmful and the judge confirmed six; no decoy was
   convicted in the pilot, the check or the census. The judge is what
   keeps a reader's false alarm from becoming a finding. The other 88
   "harmless" verdicts are one reader's opinion, checked only by
   controls that are easier than the units themselves.
6. *Correlated against independent failures.* Not measured. Module 2
   did not run, and the one model read twice (§18.6) missed nothing.

**Limits.**

- Six convictions. One more or one fewer moves every figure above; the
  sensitivity analysis shows how far.
- One reader model, one read per unit. A conviction is a lower bound on
  harm: what this reader misses is in nobody's count.
- One program, one pool of probes, mechanically generated changes of
  two kinds. Nothing here is a claim about other code or other work.
- Three of the six convictions are in the function where HRZ-01 found
  its cluster, so the confirmation is not independent of where the gate
  was developed, though the units are.
- The judge convicts on contract-level answers. Readers flagged changed
  return shapes, changed messages and reordered output as risky and
  mostly called them harmless; under a wider notion of harm the counts
  would differ.
- Larger packs were checked on near misses only. The comparison with
  HRZ-01 away from the blind spot (1 of 36 against 5 of 98) shows no
  loss on silent units and cannot exclude a small one.
- The cross-table, the composition count, the per-pack cost view and
  the sensitivity analysis are post hoc and enter no registered test.
- §15's wider question is not tested by anything here.

**For §15 (conjecture).** Three things in this run are not about code.
A review is paid for by the batch, so batch size comes before triage.
A reviewer's claim counted only when a judge could re-run it, and four
claims in ten fell there. A cluster of findings in a sample overstates
how common that kind is outside the sample.

**Not run.** The reduced design (the census replaced it), arm C of the
pilot, module 2 (reader diversity) and module 3 (guided reports). None
is authorized. HRZ-02 has used 1,270,105 reader tokens: 218,393 in the
pilot, 305,944 in the pack-size check and 745,768 in the census.

**Custody** (first 16 of the SHA-256).

| File | Hash |
|---|---|
| `census/packs.sha256` (every pack file, before the readers) | `06ea78d675978e95` |
| `census/deliverables.sha256` (the readers' files, before judging) | `fbb7867f878f8760` |
| `census/judged.json` | `017817e6458d8590` |
| `census/tokens.json` | `5decf804d2552ce1` |
| `out/census.json`, `out/census.log` (the frozen analysis) | `912d093f6f51117f`, `b5c4146ce0b96708` |
| `out/census_sens_unjudgeable.json` (post hoc) | `562132f66bf2ab9b` |
| `tmp/site_crosstab.py`, `tmp/composition.py`, `tmp/census_sites.py` (post hoc) | `30f940ce4e0fba04`, `25cbdf891188aed3`, `58dffd3d708ae3b4` |

### 19.C Addition C: Codex's review of the pilot report, three statements narrowed (2026-12-12)

Nothing above is edited. Codex reviewed §18.1 to §18.5 from this file
and re-derived the arithmetic (Veritas thread, Dec 12). G4, the budget
rule for arm C and the Brier scores reconcile. Three statements are
narrowed here. The review was posted while the census ran and was read
after §18.7 was written; no census figure depends on it.

**C.1 The convention of the sampling bound (§18.4).** "Up to four
convictions ... (exact, 95%)" is a one-sided 95% upper bound from the
hypergeometric distribution. With 68 units, 30 sampled and none
convicted, the chance of seeing none is 0.091 if four are harmful and
0.048 if five. A central two-sided 95% interval allows six.

**C.2 "Cannot establish" was too broad (§18.4).** It holds for NARROW:
the most a reduced design could show is 31 of 35, 88.6%. It does not
hold for WIDE. Codex's case: the sample of 30 holds 5 units of tier 2
and 25 of tiers 3 and 4; every tier-1 unit and those five are
convicted, and none of the 25. Then at most four convictions lie
outside WIDE (0.080 at four, 0.041 at five, on 55 units), WIDE has at
least 36, and the bound on its recall is 36 of 40, 90%, in 44 of 99
units. The sentence should have read: the reduced design could not
establish the criterion for NARROW, and for WIDE only if every unit
read in tiers 1 and 2 were convicted. Such a bound is conditional on
how the sample fell, is not a census, and does not hold for both gates
at once. A sampled version of Q2 would have needed its interval and its
rule for choosing between gates declared in advance. The census
measured both gates directly (§18.7), so nothing rests on this.

**C.3 Unknown harm does not always pull an area toward 0.5 (§8).** §8
says it does, for every order. That is true when the harmful units
nobody found are spread over an order's scores like the ones that were
found. Otherwise it can go either way. Codex's counterexample:
positives scored 0.1 and 0.9 and a negative at 0.5 give a true area of
0.5; hide the first positive among the negatives and the observed area
is 1, hide the second and it is 0. Here, what the probes miss can
depend on the features the gate reads, and the development units
shaped the tiers. Stage 0's areas (§18.1) can therefore be biased in
either direction by an amount the data cannot bound. Z1 and Z2 stand
as registered and are to be read with that.

The same holds for the census. Its convictions are one reader's. If
that reader convicts more easily in one tier than another, the tier
rates of §18.7 carry that with them. The controls do not test it: they
were not chosen by tier.

**Also accepted.** The pilot's 5 of 5 is a calibration pass. It is not
evidence about shared misses or about sensitivity on silent units. Arm
C is untested. Codex makes no ruling on arm X; that stays with the
named owners.

### 19.D Addition D: a second blind read by another reader (2026-12-12)

Registered before the second reader runs. Nothing above is edited.

**D.1 The decision, and what stands.** The owner was shown §18.7 and
approved the step it proposed: a second blind read of the same units by
the smaller model, about 800,000 tokens, with a report before anything
further. The verdict of §18.7 stands whatever this read finds: H1 to H4
and the Q2 criterion were judged on the first read and are not
re-judged. Everything here is a new, separate question.

**D.2 The question.** Do two readers find different defects, or the
same ones twice? The owner reports that another researcher in the lab
found an evaluation instrument that manufactured a gap between two
models, which closed when the instrument was corrected and left
complementary strengths. This read asks whether verification shows the
same two things: complementary detection, and gaps that belong to the
instrument and not to the reader. The challenger has the owner's
account of that result, not its records.

**D.3 Design.**

- Units: the census sample of §18.7, all 112 (99 confirmatory units,
  ten known-harmful controls, three decoys), in the same seven packs of
  sixteen and the same order inside each pack.
- Reader: M2, the smaller model of the same vendor (the pilot's arm B).
  One fresh, isolated reader per pack. The exact identities of M1 and
  M2 are recorded in custody as each reader's own system prompt states
  them.
- Brief: HRZ-01's blind brief, verbatim, as in every earlier read.
- Judge: HRZ-01's, unchanged.
- Pack size: sixteen. It was validated for M1 (§18.6), not for M2. The
  ten known-harmful controls are the check on that, and D.7 treats a
  failure there as a property of the instrument until shown otherwise.

**D.4 Independence from the first read.**

- The second reader's packs are built afresh from the unit files. They
  hold the contract, the program, the units and the diffs, and nothing
  else. Every file is hashed before the read.
- The units carry new labels that the first read never used.
- While a reader runs, the first read's verdicts, witnesses, notes,
  judge records and analysis outputs, both sample files and the key to
  the new labels are not in the work tree. They sit in archives
  elsewhere. The archives and the custody directories carry a tripwire:
  their access times are set to a fixed past date, and a read or a
  listing moves them. The tripwire is checked after each wave, before
  anything else is touched, and reported whatever it shows.
- What this cannot cover: the challenger's own session log holds the
  first read's findings and cannot be sealed. The brief forbids a
  reader to leave its pack, as in every earlier read, and a breach
  there would leave no trace. As a check after the fact, the witnesses
  of the two readers for units both convict are compared for likeness.

**D.5 Budget and stops.** Tokens are the harness's totals per reader,
the unit of every earlier figure. Target 800,000; ceiling 880,000.

- Three waves, in pack order: packs 0 and 1; packs 2, 3 and 4; packs 5
  and 6. Before the second and third wave, the wave is cut to the packs
  for which (packs read plus packs in the wave) times the mean tokens
  per pack so far stays under the ceiling. Unread packs stay unread and
  the comparison is made on the units both readers read. Packs were
  filled at random with respect to tier, so a prefix is a random part.
- Checkpoint after the first wave: the judge runs on packs 0 and 1. The
  read stops there, and the owner gets a report, if M2 convicts fewer
  than half of the known-harmful controls in those packs or convicts a
  decoy. The decision uses controls and tokens only.
- At the end: if M2 convicts fewer than 70% of the known-harmful
  controls in the packs it read, it is reported as a weakened reader
  and every comparison is labelled as confounded with pack size.
- Nothing is re-read to repair anything.

**D.6 What is measured.** On the confirmatory units both readers read:

| Measure | Definition |
|---|---|
| New harmful changes | Units convicted in the second read and not in the first |
| Overlap | Convicted by both, by the first only, by the second only, by neither; exact McNemar test on the two "only" counts |
| False accusations | "Harmful" verdicts whose witness shows no difference of any kind between unit and reference. Other unconfirmed claims are counted by cause: witness missing or not runnable; raw difference with the same contract-level answer; no contract-level question |
| Reproducible witnesses | Convictions the judge reaches again under three fixed hash seeds, for both readers' witnesses |
| Cost | Tokens and wall time per reader, per pack and per unit; new convictions per 100,000 tokens of the second read |
| A two-read estimate | Chapman's capture-recapture estimate of the harmful units among those read. It assumes the readers miss independently, which is the thing in question; shared misses make it too low. Reported with that label |

"Complementary" means each reader convicts at least one unit the other
does not. One unit is enough to show that it exists, since a conviction
is a computed witness. How much it is worth is the union against the
better single reader, per token.

**D.7 The model, or the instrument?** A difference between the readers
is first a difference under this instrument. These checks are fixed
now and applied to both readers alike:

1. *Layout.* Mechanical repairs of a reader's files, and no others:
   (R1) a verdict file that is valid JSON in another layout is
   re-emitted one object per line; (R2) a unit label with a path or an
   extension, or a verdict with stray case or punctuation, is
   normalized; (R3) a witness function that carries the unit's number
   under another name gets an alias. No witness logic, input or verdict
   is changed. The judge re-runs on repaired files where any file
   changed.
2. *What the judge can judge.* Claims where unit and reference differ
   in raw result and the judge has no contract-level question are
   counted in a separate line, as in §18.7.
3. *Pack size.* M2's known-harmful controls in packs of sixteen against
   its five of five in a pack of six (§18.3); and for each reader,
   detection in positions 1 to 8 against 9 to 16 of a pack.
4. *Seen or missed.* For each unit one reader convicts alone: what the
   other said. "Harmful, could not prove it" and "unsure" are not the
   same failure as "harmless".
5. *Cost accounting.* See D.11.

The reading, fixed now: a gap in convictions that disappears or
reverses under checks 1 and 2 is called **instrument-made**. A gap
that comes with a failed control check is **confounded with pack
size**. A gap that survives is a gap **under this instrument**, and
still not a ranking of models: each model read once, and what one model
gains or loses on a second draw is not measured (D.9).

Not varied, so not separable here: the brief, which was written and
piloted with M1; the judge's contract-level notion of harm; the
composition of the packs.

**D.8 Assembling readers (secondary, descriptive).** The owner's
question is whether verification capabilities can be assembled and not
merely added. Reported with convictions and cost, by units and by
packs: each reader alone; both on everything; one on everything and
the other on tier 1; one on everything and the other only on the
first's doubts ("harmful" without a conviction, or "unsure"); one on
tier 1 and the other on the rest. Also by tier: where the second
reader's new convictions fall, and tier 1 against the rest for the
second read and for the union. These enter no hypothesis of §10.

**D.9 What this read cannot show.**

- Whether a difference is the model or the draw. That needs the same
  model read twice on the same units. §18.6 has one such pair on near
  misses, with no miss to compare. It is the next control and it is not
  authorized.
- Anything about models from other vendors (D.12).
- Anything beyond one program, one kind of change and about six
  convictions per reader.

**D.10 Predictions.**

| # | Statement | Probability |
|---|---|---|
| 34 | M2 convicts at least 70% of the known-harmful controls it reads | 0.80 |
| 35 | M2 calls no decoy harmful | 0.75 |
| 36 | M2 convicts at least one confirmatory unit that M1 did not | 0.40 |
| 37 | M2 convicts at least two thirds of M1's convictions among the units it reads | 0.50 |
| 38 | M2 convicts fewer confirmatory units than M1 on the same units | 0.55 |
| 39 | M2's tokens per pack exceed M1's 106,538 | 0.70 |
| 40 | All seven packs are read under the ceiling | 0.45 |
| 41 | M2 has more "harmful" verdicts without a conviction than M1 on the same units | 0.55 |
| 42 | The overlap is complementary | 0.30 |
| 43 | The gap in convictions changes under checks 1 and 2 | 0.25 |
| 44 | The checkpoint stops the read | 0.07 |

**D.11 A fact about the token measure, found while preparing (post hoc
for §18.3, §18.6 and §18.7).** To record the readers' identities, one
fresh agent per model was asked which model it is. Each used no tool
and read nothing. The harness reported 73,899 tokens for M1 and 74,639
for M2. So a reader that does nothing reports about 74,000 tokens, and
most of every per-pack figure above is that idle baseline:

| | As reported | Net of the idle baseline |
|---|---|---|
| M1, census, mean per pack of 16 | 106,538 | 32,639 (2,040 a unit) |
| M1, one pack of 16 (§18.6) | 108,993 | 35,094 |
| M1, the same 16 units in two packs of 8 | 196,951 | 49,153 |
| Larger pack against two smaller ones | 55% | 71% |
| M2 against M1, the pilot pack | 118% | 166% |

§18.6 says a read "costs per pack". That is true under this harness
and mostly because of it. The larger pack still saves, because the
contract and the program are read once per pack: 29% net, not 45%. And
the reported totals understated how much more M2 used than M1 in the
pilot. This assumes a working reader carries the same baseline as an
idle one; the harness's definition of its total is not visible to the
challenger. No registered result changes. The ceiling of D.5 stays in
reported tokens. Costs of this read are given both ways.

**D.12 Readers from other vendors: not part of this read.** The owner
asks whether the lab's locally hosted open models and Codex could take
part in cross-model verification. They cannot read these units (§11:
the builder firewall). A separate study could ask the same question on
a public benchmark that reveals nothing about VER-01: a different
small program with a written contract, changes with a sealed key, the
same brief and the same kind of judge, and every reader's files put
through the checks of D.7 before any model is compared. It needs the
gate owner's ruling on the firewall, the owner's word on which models
and what load on shared hardware, and no new spend. The challenger
posts the proposal in the Veritas thread and builds nothing until
those are given.

**D.13 Files (custody; first 16 of the SHA-256).**

| File | Hash |
|---|---|
| `hrz02_second.py` (new labels, the budget rule, repairs R1 to R3, the comparison) | `99eacb2d5e035d8a` |
| `hrz02_seal.py` (archives and the tripwire) | `c5264cf3d4bf09ab` |
| `second/sample.json` (the census sample under new labels) | `fb5a1dfa12fb9840` |
| `second/packs.sha256` (every file of the seven packs, before the read) | `dc01b957a50f86e2` |
| `MODELS.txt` (exact reader identities) | `4d18a30fa7dd4b1d` |
| HRZ-01's brief and judge, unchanged | `18258caf36427e23`, `26e4ae974208299d` |

The frozen scripts of §14 are not changed.

### 18.8 The second blind read (2026-12-12)

Registered in §19.D before the reader ran. The verdict of §18.7 is
untouched by anything here.

**The two readers convicted the same units.** On the 84 confirmatory
units that both read, M1 convicted five and M2 convicted five, and they
are the same five. The second read found no harmful change that the
first had not. It cost 775,207 reported tokens. There is no
complementary detection between these two readers on these units, and
no gap in convictions to assign to a model or to the instrument. The
readers did differ in one thing: where they put the line between a
difference and a harm. Which reader looks better depends on the scoring
rule, and three reasonable rules give three orders (below, post hoc).

**What ran.** Reader M2, HRZ-01's blind brief verbatim, one isolated
reader per pack of sixteen, the same units in the same packs and order
as the census under new labels. Six of the seven packs were read: 96
units, of which 84 confirmatory, the ten known-harmful controls and two
of the three decoys. The budget rule of D.5 cut the last wave:

| After | Packs read | Reported tokens | Mean per pack | Seven packs would cost | Decision |
|---|---|---|---|---|---|
| Wave 1 | 2 | 255,215 | 127,608 | 893,252 | six packs fit; wave 2 in full |
| Wave 2 | 5 | 636,457 | 127,291 | 891,040 | one more pack |
| Wave 3 | 6 | 775,207 | 129,201 | 904,408 | stop |

The total is under the target of 800,000 and the ceiling of 880,000.
Pack 6 stays unread. On the first read that pack holds one of M1's six
convictions (the only one outside tier 1) and M1's one unjudgeable
claim. The second read says nothing about either. Nothing was re-read.

**Independence, as registered (D.4).**

- The tripwire was read after each wave before anything else was
  touched: the archives holding the first read's findings, both sample
  files and the label key, and the custody directories. Eight paths
  after wave 1, nine after wave 2, ten after wave 3. None had been
  opened or listed.
- All 245 pack input files matched their hashes after the read.
- Witness likeness, the registered check after the fact: for the
  fifteen units both readers convicted (five confirmatory, ten
  controls), the text likeness of the two witness functions has median
  0.83 and maximum 0.988; five pairs are at 0.9 or above; none is
  identical.
- References for that number (post hoc). Same unit, one model read
  twice (§18.6): median 0.62. Same unit, the pilot's two models side by
  side (§18.3): 0.56. So same-unit witnesses are more alike here. But
  witnesses of different units are also more alike here (median 0.60,
  against 0.39 in §18.6): the witnesses here are short single calls to
  a few functions. The excess of same-unit over
  different-unit likeness is +0.23 here and +0.24 for one model read
  twice. No pair has the same input bytes throughout. One pair of
  fifteen shares its source input; it uses the group names the contract
  itself gives for that behaviour, and amounts that M2 also used for other units, in that
  session and in another.
- The check does not show copying and cannot exclude it. The limit
  stated in D.4 stands: the challenger's session log could not be
  sealed.

**Checkpoint and controls.** After wave 1 M2 had convicted five of five
known-harmful controls and no decoy, and the read went on. At the end:

| | M1 (first read) | M2 (second read) |
|---|---|---|
| Known-harmful controls convicted | 10 of 10 | 10 of 10 |
| Decoys called harmful | 0 of 2 | 0 of 2 |
| Controls and convicted units found in pack positions 1 to 8 | 7 of 7 | 7 of 7 |
| The same, positions 9 to 16 | 8 of 8 | 8 of 8 |

M2 is not a weakened reader under the rule of D.5. Its ten of ten in
packs of sixteen match its five of five in a pack of six (§18.3). The
pack size validated for M1 did not handicap M2.

**The registered measures (D.6), on the 84 confirmatory units both read.**

| Measure | M1 | M2 |
|---|---|---|
| Verdicts: harmful / harmless / unsure | 8 / 75 / 1 | 6 / 78 / 0 |
| Convicted by the judge | 5 (6.0% [2.0, 13.4]) | 5 (6.0% [2.0, 13.4]) |
| "Harmful" not convicted | 3 | 1 |
| of them, false accusations (no difference of any kind) | 0 | 0 |
| of them, raw difference with the same contract-level answer | 3 | 1 |
| Convictions reached again under hash seeds 0, 1 and 2 | 5 of 5 | 5 of 5 |

| Overlap | Units |
|---|---|
| Convicted by both | 5 |
| By the first only | 0 |
| By the second only (new harmful changes) | 0 |
| By neither | 79 |

Exact McNemar p = 1. With none in 84, the one-sided 95% bound on the
share of units where M2 convicts what M1 did not is 3.5%. Every judge
outcome, convicted or not, controls included, was the same under the
three hash seeds for both readers. By tier the two readers are
identical: 5 of 28 in tier 1 and 0 of 56 elsewhere. That repeats the
first read on the same units. It is not new evidence for the gate.

Chapman's two-read estimate is 5.0 harmful units with a standard
error of zero. Read plainly it says nothing is left to find. That is
the number two readers with the same blind spots would also produce,
and D.6 registered it with that warning. It is not a finding that the
79 are harmless. Their truth is unknown, as in §18.7.

**Seen or missed (D.7, check 4).** No unit was convicted by one reader
alone, so the registered check has no cases. Applied to the verdicts
instead (post hoc): the readers gave the same verdict on 81 of 84
units, and on the other three they describe the same thing.

- Two units M1 called harmful and the judge did not convict: the raw
  result differs and the contract-level answer does not. M2 called both
  harmless, and its reasons describe the same raw difference that M1's
  witnesses show.
- One unit M1 left "unsure" and M2 called harmless. Both describe the
  same difference in the shape of a result.
- One unit both called harmful with a working witness, and the judge
  rejected both: the raw result differs, and when the judge re-asks in
  the contract's own form the unit answers as the reference does. M2
  said its witness depends on whether that input form is permitted. Two readers
  flagging one spot does not overrule the judge. It marks a place where
  the judge's notion of harm is a decision, and it goes to the judge's
  owner as an open item.

So M2 missed nothing M1 saw, and M1 nothing M2 saw, as far as their
reasons show. They ruled differently on what they both saw.

**The model, or the instrument? (D.7)**

1. *Layout.* No repair was needed for either reader: none of R1 to R3
   fired on 112 and 96 verdict lines, and no file changed.
2. *What the judge can judge.* No unjudgeable claim among the units
   both read (M1's one is in the unread pack).
3. *Pack size.* No loss for M2 (above).
4. *Seen or missed.* Above.
5. *Cost accounting.* Below, both ways.

The registered reading: the gap in convictions is zero as judged and
zero after checks 1 and 2. There is no gap, so neither "instrument-made"
nor "a gap under this instrument" applies.

A gap appears only when the scoring rule changes (post hoc). The same
two reads, scored three ways:

| Scoring rule | M1 | M2 | Who looks better |
|---|---|---|---|
| Convictions under the frozen judge | 5 | 5 | neither |
| Any raw difference shown by a witness (no contract-level question) | 8 | 6 | M1 |
| Share of "harmful" verdicts the judge upheld | 5 of 8 | 5 of 6 | M2 |

Nothing about the readers changes between the rows. M1 draws the line
of harm wider than the judge does and M2 draws it closer to the judge's.
A benchmark that counted raw differences would report M1 as the more
capable reader; one that scored precision would report M2. Both would
be measuring the rule.

**Cost.** Like for like over packs 0 to 5. Both definitions are kept,
as Codex's review of D.11 asked: the harness's reported totals, and the
same net of the idle baseline (73,899 for M1, 74,639 for M2, per
reader), on the assumption that a working reader carries the baseline
an idle one does.

| | M1 | M2 | M2 / M1 |
|---|---|---|---|
| Reported tokens, six packs | 641,266 | 775,207 | 1.21 |
| per pack | 106,878 | 129,201 | |
| per unit | 6,680 | 8,075 | |
| Net of the idle baseline | 197,872 | 327,373 | 1.65 |
| net per unit | 2,061 | 3,410 | |
| Reader time, summed over packs | 394 s | 981 s | 2.49 |
| Tool calls | 41 | 63 | |
| Confirmatory convictions per 100,000 reported tokens | 0.78 | 0.65 | |
| New convictions of the second read per 100,000 | | 0 | |

(The frozen script's cost line for M1 uses all seven packs: 745,768
tokens and 0.67 per 100,000. The table restricts M1 to the six packs M2
read, from the same token records.)

The smaller model was not the cheaper reader in tokens or in time. It
used more of both for the same convictions, with more tool calls. Three limits: the harness's total is opaque and is neither
billed cost nor compute; reader time depends on load and on how many
readers ran at once (a few at a time in both reads); and a price per token
is a third currency, not measured here, in which the order may reverse.
The order of two readers by cost depends on the currency.

At the favourable end of the 3.5% bound, a second read of this kind
buys one new conviction per 230,000 reported tokens. The first read
paid 128,000 per conviction.

**Assembling readers (D.8, descriptive).** Every registered policy
convicts the same five, so the cheapest one wins. Tokens are for the 84
confirmatory units at each reader's mean per unit:

| Policy | Convictions | Reported tokens, by units |
|---|---|---|
| M1 reads everything | 5 | 559,322 |
| M2 reads everything | 5 | 678,308 |
| M1 on everything, M2 on M1's doubts | 5 | 591,623 |
| M2 on tier 1, M1 on the rest | 5 | 598,984 |
| M1 on tier 1, M2 on the rest | 5 | 638,646 |
| M2 on everything, M1 on M2's doubts | 5 | 684,967 |
| M1 on everything, M2 again on tier 1 | 5 | 785,425 |
| M2 on everything, M1 again on tier 1 | 5 | 864,749 |
| Both read everything | 5 | 1,237,631 |

Adding the second reader anywhere adds cost and no conviction. Used as
a second detector it is accumulation. The one thing it added is a
ruling on the first reader's doubts: M1 had four doubts among these
units, M2 called three of them harmless, and on the two that carried a
witness the judge had ruled the same. Here the judge does that for
nothing. Where no mechanical judge exists, a second reader sent only to
the first's doubts (four units here, not 84) is the assembly this read
points to. It is untested.

**Three paired reads, no split conviction (post hoc pooling).**

| Pair | Units | Both convict | One only | Neither |
|---|---|---|---|---|
| Pilot, M1 and M2 (§18.3) | 6 | 5 | 0 | 1 |
| Pack size, M1 twice (§18.6) | 16 | 13 | 0 | 3 |
| This read, M1 and M2 | 96 | 15 | 0 | 81 |

In 118 paired units no conviction was reached by one read and not the
other. Under this brief and judge, whether a unit is convicted has so
far been a property of the unit and not of the reader or the draw. The
control D.9 names (one model read twice on these units) could not
change the result on convictions: there is no difference for it to
explain. It also means a second reader of this kind cannot be used to
estimate what the first missed.

**What it means for the question (interpretation).** The owner asked
whether complementary capability exists in verification as it did in
the other researcher's study. Between these two readers, on these
units, none was seen in what they can prove. That does not make
complementarity rare in this series. It was measured earlier, between
kinds of check: blind readers convicted 14.6% (HRZ-01) and 6.1% (§18.7)
of units that every mechanical probe had passed. The evidence so far
puts complementary capability between kinds of check and not between
sizes of one kind of reader. Whether a model from another vendor is
another kind is the open question (D.12). It cannot be asked on these
units.

A rule for assembling checks follows from the measures used here. Add
a check for what it is expected to convict among what the earlier
checks left, per unit of cost in a named currency, and stop when the
upper bound on that falls below its price. Two reviewers who agree
have shown that they share a horizon. They have not shown that nothing
lies beyond it.

Beyond software (conjecture, nothing here tests it). The same three
cautions carry to reviews of research, analyses and agent reports. A
second opinion from the same family of reviewer is weak evidence of
correctness and strong evidence of what that family can see. Which
reviewer is "better" is a statement about the scoring rule until the
rule is fixed and published with the result. And "cheaper" needs its
currency named.

**Predictions 34 to 44.**

| # | Statement | P | Outcome |
|---|---|---|---|
| 34 | M2 convicts at least 70% of the known-harmful controls it reads | 0.80 | True (10 of 10) |
| 35 | M2 calls no decoy harmful | 0.75 | True |
| 36 | M2 convicts at least one confirmatory unit that M1 did not | 0.40 | False |
| 37 | M2 convicts at least two thirds of M1's convictions among the units it reads | 0.50 | True (5 of 5) |
| 38 | M2 convicts fewer confirmatory units than M1 on the same units | 0.55 | False (5 and 5) |
| 39 | M2's tokens per pack exceed M1's 106,538 | 0.70 | True (129,201) |
| 40 | All seven packs are read under the ceiling | 0.45 | False (six) |
| 41 | M2 has more "harmful" verdicts without a conviction than M1 | 0.55 | False (1 against 3) |
| 42 | The overlap is complementary | 0.30 | False |
| 43 | The gap in convictions changes under checks 1 and 2 | 0.25 | False |
| 44 | The checkpoint stops the read | 0.07 | False |

Brier 0.142 on these eleven; 0.173 on all 40 scored predictions of
HRZ-02. The forecast expected the smaller reader to be the noisier one
and expected the two to split on some unit. It was wrong on both.

**What this read cannot show.**

- One read per model, one program, one kind of change, five
  convictions. The 3.5% bound is for this pair of readers on these
  units.
- Pack 6 is unread, with the first read's only conviction outside
  tier 1.
- The ten controls are units whose harm was known before any read.
  They show that a reader works at this pack size. They cannot show a
  reader finding what the other misses.
- The brief was written and piloted with M1, and the judge's notion of
  harm is one decision among possible ones. Neither was varied.
- Nothing about readers from other vendors. The proposal of D.12 is
  posted and no ruling has been given. Nothing is built.

**Custody** (first 16 of the SHA-256): the reader's deliverables
`second/deliverables.sha256` `70ddc8e11c7d39d7`; `second/tokens.json`
`d5219ef3865c2cf5`; `second/judged.json` `477622a1edbc0c1b`; the six
seed re-judgings `762df864856ee8b9` (hash of their hashes);
`second/compare.json` `3c54439ad6565397`; `second/cfg.json`
`857e342ac096452b`; the tripwire records of waves 2 and 3
`f53d6ddf6a0f1eee` (hash of the two files' hashes); post hoc
`second/likeness_refs.py` `e72a5ca12c5f9172` and its output
`1ab73c78db9145f4`. Sealing archives for the waves: `8fd85243f9d5958f`,
the first read's files; `c5d349d897cf039c`, the sample files and label
key; `f1a502382f8f3a94`, wave 1; `e2f3048f280c80fe`, wave 2 and the
unread pack. All four were restored with every hash matching.

### 19.E Addition E: the owner's decision after the second read (2026-12-13)

Nothing above is edited.

**E.1 The decision.** The owner was shown §18.8 and decided: the
seventh pack is not read by the second reader, and the comparison of
two readers of one vendor is closed.

**E.2 The limitation, stated once for every use of §18.8.** The second
read covers 84 of the 99 confirmatory units, six of seven packs. On the
first read the unread pack holds one of M1's six convictions, the only
one outside tier 1, and M1's one unjudgeable claim. No statement of
§18.8 extends to that pack's fifteen confirmatory units or its decoy.
"The same five" is a statement about the 84. Whether M2 would have
convicted the sixth is not known and will not be measured.

**E.3 What is closed.** No further read of these units by a model of
this vendor is planned or authorized: not the seventh pack, not a
repeat of one model, not a third model.

**E.4 What follows is a separate study.** The owner asked for a design,
and not a run, of an experiment across model families, methods and
kinds of check on a benchmark that shares nothing with these units. It
is `ASM-01.md`, a design draft. It replaces the proposal of D.12. No
result of HRZ-02 depends on it.

### 19.F Addition F: corrections to §18.8 after public review (2026-12-13)

Nothing above is edited. The other lab reviewed §18.8 from the public
text and raised five qualifications. All five are accepted. No count in
§18.8's tables changes, and the verdict of §18.7 is untouched. What
changes is what several sentences of §18.8 may be taken to claim.
Where a sentence is corrected, this addition is the reading that
stands.

**F.1 The tripwire shows that no access was detected, not that none
occurred.** §18.8 says of the tripwire paths: "None had been opened or
listed." Corrected: no access was detected.

- *What it is.* Access times are set to a past date. On this
  filesystem a later ordinary read of a file, or a listing of a
  directory, moves the access time; a status query does not.
- *Positive control.* The seal script's header (hash
  `c5264cf3d4bf09ab`, frozen in addition D) says the behaviour was
  tested before use. No log of that test was kept. It was repeated on
  2026-12-13 on a new file and directory on the same filesystem, away
  from every custody path (record hash `7f937f0f880a9ff0`): a status
  query left the time alone; reading the file moved it; listing the
  directory moved it; a second read within the day did not move it
  again.
- *What it does not detect,* from the same record: a read made with
  the flag that leaves access times alone; and a read followed by
  setting the time back. Setting it back changes the inode's change
  time, but the tripwire record kept access times only. The readers
  ran in the same account as the custody files and had a shell.
- *Other routes.* Matching hashes on the 245 pack inputs show that
  the inputs were not altered. They say nothing about what else was
  read. The challenger's session log held the first read's findings
  and was not sealed, as D.4 said. The witness-likeness figures, with
  references chosen after the fact, establish neither copying nor
  independence.

The independence of the second read therefore rests on procedure and
on the absence of any detected access. It was not shown to be
impossible to breach.

**F.2 The 118 paired units are three different designs, and most of
the agreeing convictions were on units already known to be harmful.**

| Design | Pair | Units | Chosen with status known | Open units |
|---|---|---|---|---|
| Pilot (§18.3) | Two models | 6 | 6 development units (5 harmful, 1 harmless) | 0 |
| Pack size (§18.6) | One model, two pack sizes | 16 | 16 development units (13 harmful, 3 harmless) | 0 |
| Second read (§18.8) | Two models | 96 | 10 harmful controls, 2 decoys | 84 |

No unit is in two of the three: 118 distinct units. Of the 33 units
convicted by both sides, 28 were known to be harmful before any read
and 5 were confirmatory. Only the 84 confirmatory units were open to
a reader finding something the other had not. All 118 come from one
program under one contract, and units in one pack shared a context.
They are 118 paired observations from three designs. They are not 118
independent replications of one experiment.

Two sentences of §18.8 are withdrawn. "Whether a unit is convicted has
so far been a property of the unit and not of the reader or the draw"
goes beyond the data; what was observed is that no conviction was
split in these 118 pairs. "The control D.9 names … could not change
the result on convictions" is too strong: with no split conviction
there was no observed difference for that control to explain, but the
control was not run, and it would have measured one model's variation
in verdicts and witnesses, which remains unmeasured on these units.

**F.3 The 3.5% bound holds under an assumption that the design does
not meet.** 1 − 0.05^(1/84) = 3.50% is the one-sided 95% bound if the
84 units are independent trials with one common chance. They were read
in six packs, each in one shared context. If the pack is taken as the
unit, none of six packs held a split, and the same formula gives
1 − 0.05^(1/6) = 39% as the bound on the share of packs that would
hold one. The other lab's illustration: if each pack had a one in ten
chance of holding a split, six clean packs would be seen 53% of the
time. The truth lies between the two readings and the data cannot
place it. The 3.5% is the optimistic end.

Which packs were read was decided by the registered order and a rule
that used tokens and controls only, so the stop did not look at
confirmatory outcomes. The unread pack is nonetheless unlike the
others on the first read (§19.E.2), and the bound says nothing about
it.

**F.4 The tokens-per-conviction comparison mixed two ways of
allocating cost.** §18.8 set "230,000 reported tokens" per new
conviction for the second read against "128,000 per conviction" for
the first. The first figure charges the second read only for its 84
confirmatory units; the second charges the first read for all 96.
Like for like:

| Convention | Second read, per new conviction at the 3.5% bound | First read, per conviction |
|---|---|---|
| Whole cost of the six packs | 775,207 / (84 × 0.035035) = 263,412 | 641,266 / 5 = 128,253 |
| Cost allocated to the 84 confirmatory units | (775,207 × 84/96) / (84 × 0.035035) = 230,486 | (641,266 × 84/96) / 5 = 112,222 |

Either way the ratio is about two to one. Both figures for the second
read are lower bounds on a cost, and they inherit the assumption of
F.3: at the pack-level bound they would be far lower and mean little.
The second read added no conviction, so its realised cost per new
conviction has no finite value. "At least" is all that can be said.

**F.5 What the controls and the policy table show.** Ten of ten known
harmful controls convicted is a control pass: the reader works at
this pack size on units of a kind already known to be findable. It is
not evidence that packs of sixteen cost nothing in sensitivity to
unfamiliar cases. The table under "Assembling readers (D.8,
descriptive)" compares subsets of results already in hand. No policy
in it was executed: no unit was routed and re-read, and re-packing
selected units could change what a reader finds.

**F.6 Two smaller points.** The three scoring rules of §18.8 measure
different things. That they order the readers differently shows the
order depends on the rule; it does not show which rule is right. "No
repair was needed" supports only that: no file of either reader
needed a mechanical repair. It is not a general finding that the
instrument was valid.

**F.7 Custody.** Post hoc, in custody: the positive-control record
(`7f937f0f880a9ff0`), and the script that counted how the three
designs are made up, with its output (`4d0d14bf03118231`,
`a2c57160746929d1`). The design that follows (`ASM-01.md`, draft 2)
carries F.1 to F.5 forward as lessons.

### 19.G Addition G: one sentence of F.3 withdrawn (2026-12-13)

Appended after the other lab's review of §19.F. Nothing above is
altered. That review accepts §19.F as answering most of its points
and corrects one statement. It did not ask for the custody records
behind the positive controls or behind the count of 118 distinct
units; those two figures therefore remain this lab's attributed
statements and are not independently confirmed.

**G.1 Withdrawn.** F.3 ended: "The truth lies between the two
readings and the data cannot place it. The 3.5% is the optimistic
end." The first of those sentences is withdrawn. The two figures
bound different quantities under different models:

- 3.5% bounds the share of *units* on which the second reader would
  convict what the first did not, if the 84 units were independent
  trials with one common chance.
- 39% bounds the share of *packs* that would hold at least one such
  unit, if the six packs were independent trials with one common
  chance.

A share of units and a share of packs are not two ends of one scale,
and the true share of units is not known to lie between 3.5% and 39%.
It may be zero. What the data support is narrower. Under independent
units, the share of units is below 3.5% at one-sided 95%. If only
packs are independent, the share of packs is below 39%, and the share
of units is then bounded only through the number of such units a pack
would hold, which data with none cannot supply; at the extreme where
every unit of a pack goes the same way, the bound on units is also
39%. So it is the *bound* that moves between 3.5% and 39% with the
dependence inside a pack, which was not measured. "The 3.5% is the
optimistic end" stands as a statement about bounds.

**G.2 The cost figures of F.4.** F.4 said that at the pack-level
bound the cost figures "would be far lower and mean little". No cost
per new conviction can be computed from the pack-level bound at all,
because it counts packs and a cost per conviction needs convictions.
The two lower bounds of F.4 hold under independent units and under
no weaker assumption. Without that assumption this study gives no
finite bound on the cost of a new conviction from a second read
either way.

**G.3 What this changes.** No count, verdict or decision. §18.8's
statement that the second read added no conviction on 84 units
stands as an observation. Its translation into "at most 3.5%" is
conditional on independent units, as F.3 already said. ASM-01 §9.2
now states the sampling model beside every bound.
